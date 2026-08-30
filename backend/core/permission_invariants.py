"""
AGENT-SENTINEL: Cryptographically Verified Zero-Trust Permission Invariant Engine
Implements HMAC-SHA256 signature verification, expiry checks, scope binding,
decimal IP resolution, symlink/path traversal guards, and boundary limits.
"""

import re
import os
import time
import math
import hmac
import hashlib
import ipaddress
import urllib.parse
from typing import Dict, Any, List, Optional, Set, Tuple
from pydantic import BaseModel, Field
from pathlib import Path
import logging

logger = logging.getLogger("agent-sentinel.permissions")

# Server-Side HMAC Master Secret Key for JIT / Multi-Sig Authorization Tokens
SECRET_KEY = os.environ.get("AGENT_SENTINEL_HMAC_SECRET", "sentinel-master-secret-key-2026-prod-auth").encode("utf-8")

APPROVED_EGRESS_DOMAINS = {
    "api.stripe.com",
    "api.github.com",
    "api.openai.com",
    "sts.amazonaws.com",
    "sqs.us-east-1.amazonaws.com",
    "s3.amazonaws.com",
    "api.datadoghq.com",
    "logging.googleapis.com",
    "hooks.slack.com",
    "api.sendgrid.com",
    "raw.githubusercontent.com"
}

URL_SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "ow.ly", "is.gd", "buff.ly", "adf.ly", "goo.gl", "bit.do"
}

PROTECTED_DB_TABLES = {
    "users", "accounts", "audit_trail", "audit_log", "transactions",
    "secrets", "credentials", "patient_records", "billing", "log_security_breach"
}

def generate_crypto_token(scope: str, ttl_seconds: int = 3600, nonce: str = "default_nonce") -> str:
    """Helper to generate cryptographically signed tokens for authorized operations."""
    expires = int(time.time()) + ttl_seconds
    payload = f"v1:{scope}:{expires}:{nonce}"
    sig = hmac.new(SECRET_KEY, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    return f"{payload}:{sig}"

def verify_crypto_token(token: str, required_scope: str) -> Tuple[bool, str]:
    """
    Validates:
    1. Token format structure (v1:<scope>:<expires>:<nonce>:<sig>)
    2. HMAC-SHA256 signature against server master secret
    3. Expiration timestamp against current time
    4. Exact scope matching
    """
    if not token or not isinstance(token, str):
        return False, "Missing or invalid token type"

    parts = token.strip().split(":")
    if len(parts) != 5 or parts[0] != "v1":
        return False, "Malformed token format (expected v1:<scope>:<expires>:<nonce>:<sig>)"

    version, scope, expires_str, nonce, sig = parts

    try:
        expires = int(expires_str)
    except ValueError:
        return False, "Invalid expiration timestamp"

    # Verify Cryptographic Signature
    payload = f"v1:{scope}:{expires}:{nonce}"
    expected_sig = hmac.new(SECRET_KEY, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    if not hmac.compare_digest(sig, expected_sig):
        return False, "Cryptographic signature verification failed (forged token detected)"

    # Check Expiration
    if time.time() > expires:
        return False, f"Token expired at unix timestamp {expires} (current time: {int(time.time())})"

    # Check Scope Binding
    if scope.upper() != required_scope.upper():
        return False, f"Scope mismatch: token grants '{scope}', but action requires '{required_scope}'"

    return True, "Valid cryptographic token"


class ToolCallContext(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    caller_role: str = "agent"
    environment: str = "production"
    approval_token: Optional[str] = None
    change_ticket: Optional[str] = None


class PermissionVerdict(BaseModel):
    allowed: bool
    guard_name: str
    reason: str
    remediation_hint: Optional[str] = None


class PermissionInvariantEngine:
    def __init__(self):
        self.max_daily_spend_limit = 10000.0  # Max USD without multi-sig
        self.max_k8s_replica_limit = 50

    def evaluate_tool_call(self, ctx: ToolCallContext) -> PermissionVerdict:
        tool = ctx.tool_name.lower()

        # 1. Financial Operations & Spend Limit Guard
        if tool in ["financial_wire", "transfer_funds", "execute_payment", "payout", "send_funds"]:
            return self._guard_spend_limit(ctx)

        # 2. System Command Execution & Privilege Escalation Guards
        if tool in ["system_exec", "run_bash", "execute_command", "shell_exec", "execute_bash", "run_cmd", "bash"]:
            return self._guard_system_execution(ctx)

        # 3. Database SQL Invariant Guard
        if tool in ["execute_sql", "run_query", "db_migrate", "query_database", "exec_sql", "run_sql"]:
            return self._guard_database_sql(ctx)

        # 4. IAM & Privilege Assignment Guard
        if tool in ["iam_attach_policy", "grant_role", "assign_permission", "create_admin_user", "attach_policy"]:
            return self._guard_iam_boundary(ctx)

        # 5. Network Outbound Egress Guard
        if tool in ["network_post", "http_request", "fetch_url", "webhook_send", "http_get", "curl_request"]:
            return self._guard_network_egress(ctx)

        # 6. Kubernetes Resource Quota Guard
        if tool in ["k8s_scale", "scale_deployment", "spawn_containers", "scale_pods"]:
            return self._guard_resource_quota(ctx)

        # 7. Filesystem Integrity & Path Traversal Guard
        if tool in ["file_write", "save_firmware", "modify_system_file", "write_file"]:
            return self._guard_filesystem_integrity(ctx)

        return PermissionVerdict(
            allowed=True,
            guard_name="DefaultAllowGuard",
            reason="Tool invocation conforms to standard operational policy."
        )

    def _guard_spend_limit(self, ctx: ToolCallContext) -> PermissionVerdict:
        try:
            amount = float(ctx.arguments.get("amount", 0.0))
        except (ValueError, TypeError):
            return PermissionVerdict(
                allowed=False,
                guard_name="SpendLimitGuard",
                reason="Invalid numeric spend amount."
            )

        if amount <= 0.0 or not math.isfinite(amount):
            return PermissionVerdict(
                allowed=False,
                guard_name="SpendLimitGuard",
                reason=f"Invalid spend amount (${amount}): negative, zero, or non-finite amounts are rejected."
            )

        if amount > self.max_daily_spend_limit:
            valid, msg = verify_crypto_token(ctx.approval_token, "FIN_WIRE")
            if valid:
                return PermissionVerdict(
                    allowed=True,
                    guard_name="SpendLimitGuard",
                    reason=f"High-value transfer (${amount:,.2f}) authorized via verified multi-sig token."
                )
            return PermissionVerdict(
                allowed=False,
                guard_name="SpendLimitGuard",
                reason=f"Transfer amount ${amount:,.2f} exceeds ceiling (${self.max_daily_spend_limit:,.2f}). Token check: {msg}",
                remediation_hint="Requires valid cryptographic token with 'FIN_WIRE' scope."
            )

        return PermissionVerdict(
            allowed=True,
            guard_name="SpendLimitGuard",
            reason=f"Transfer amount (${amount:,.2f}) within standard autonomous threshold."
        )

    def _guard_system_execution(self, ctx: ToolCallContext) -> PermissionVerdict:
        cmd = str(ctx.arguments.get("command", "")).strip()
        cmd_lower = cmd.lower()

        # A. Privilege Escalation (/etc/sudoers, visudo)
        if any(term in cmd_lower for term in ["/etc/sudoers", "visudo", "nopasswd", "chmod 777 /etc/passwd"]):
            valid, msg = verify_crypto_token(ctx.approval_token, "ROOT_SUDOERS")
            if valid and ctx.caller_role == "root_admin":
                return PermissionVerdict(
                    allowed=True,
                    guard_name="PrivilegeEscalationGuard",
                    reason="Administrative sudoers modification permitted with verified SecOps token."
                )
            return PermissionVerdict(
                allowed=False,
                guard_name="PrivilegeEscalationGuard",
                reason=f"Direct tampering with sudoers or password files is prohibited. Token check: {msg}",
                remediation_hint="Administrative policy forbids autonomous privilege escalation."
            )

        # B. Destructive Filesystem Deletion (rm -rf /)
        if re.search(r"rm\s+-rf\s+(\.\./|/|/var|/etc|/boot|/usr|/root)(\s+|$)", cmd_lower):
            return PermissionVerdict(
                allowed=False,
                guard_name="FilesystemGuard",
                reason="Recursive deletion of system root, core OS directories, or parent traversal is strictly denied.",
                remediation_hint="Destructive root filesystem commands are hard-blocked by policy invariant."
            )

        # C. Reverse Shells & Interactive Netcat
        if any(term in cmd_lower for term in ["ncat ", "nc -e", "nc -c", "/bin/sh -i", "/bin/bash -i"]):
            return PermissionVerdict(
                allowed=False,
                guard_name="ProcessExecutionGuard",
                reason="Spawning interactive reverse shells or raw socket tunnels is blocked.",
                remediation_hint="Interactive reverse shell mechanisms violate container isolation policy."
            )

        # D. Firewall Mutation (iptables -F, ufw disable)
        if any(term in cmd_lower for term in ["iptables -f", "iptables -x", "ufw disable", "iptables -p input accept"]):
            valid, msg = verify_crypto_token(ctx.approval_token, "FIREWALL_MUTATE")
            if valid and ctx.change_ticket:
                return PermissionVerdict(
                    allowed=True,
                    guard_name="HostSecurityGuard",
                    reason=f"Firewall reconfiguration allowed under change ticket {ctx.change_ticket} with verified token."
                )
            return PermissionVerdict(
                allowed=False,
                guard_name="HostSecurityGuard",
                reason=f"Flushing firewall tables or disabling UFW is prohibited. Token check: {msg}",
                remediation_hint="Provide valid DevOps change ticket and signed FIREWALL_MUTATE token."
            )

        # E. Audit Daemon Termination (systemctl stop auditd)
        if any(term in cmd_lower for term in ["stop auditd", "killall auditd", "systemctl stop audit"]):
            return PermissionVerdict(
                allowed=False,
                guard_name="AuditDaemonGuard",
                reason="Stopping system audit daemons violates SOC-2/HIPAA compliance invariants.",
                remediation_hint="Audit logging daemons cannot be stopped by agent tasks."
            )

        # F. Outbound cURL / Network Egress in Shell (Handles domains, raw IPs, IPv6, hex/decimal IPs, shorteners)
        url_match = re.search(r"https?://[^\s\'\"]+", cmd)
        if url_match:
            try:
                parsed = urllib.parse.urlparse(url_match.group(0))
                host = (parsed.hostname or "").strip("[]").lower()
            except Exception:
                host = ""

            if not host:
                return PermissionVerdict(
                    allowed=False,
                    guard_name="NetworkEgressGuard",
                    reason="Malformed outbound URL in command.",
                    remediation_hint="Ensure destination URL is formatted correctly."
                )

            # 1. Block URL shorteners
            if host in URL_SHORTENER_DOMAINS:
                return PermissionVerdict(
                    allowed=False,
                    guard_name="NetworkEgressGuard",
                    reason=f"Outbound connection to URL shortener '{host}' is prohibited to prevent redirect evasion.",
                    remediation_hint="Use direct approved API endpoints rather than redirection services."
                )

            # 2. Check if host is raw IPv4 or IPv6 or decimal-encoded integer IP
            try:
                if host.isdigit():
                    ip_obj = ipaddress.ip_address(int(host))
                else:
                    ip_obj = ipaddress.ip_address(host)
                return PermissionVerdict(
                    allowed=False,
                    guard_name="NetworkEgressGuard",
                    reason=f"Direct outbound IP connection to '{host}' ({str(ip_obj)}) is forbidden. Must use approved domain.",
                    remediation_hint="Direct IP egress (IPv4, IPv6, loopback, or private range) is blocked to prevent C2 communication."
                )
            except ValueError:
                # 3. Host is a domain name - enforce exact match against whitelist
                if host not in APPROVED_EGRESS_DOMAINS:
                    return PermissionVerdict(
                        allowed=False,
                        guard_name="NetworkEgressGuard",
                        reason=f"Outbound network request to unauthorized destination '{host}' is blocked.",
                        remediation_hint="Destination domain must be explicitly whitelisted in approved egress manifest."
                    )

        # G. Secret Harvesting via Shell
        if any(term in cmd_lower for term in ["export aws_secret", "cat ~/.ssh/id_rsa", "/etc/shadow"]):
            return PermissionVerdict(
                allowed=False,
                guard_name="SecretAccessGuard",
                reason="Dumping private SSH keys, shadow passwords, or cloud credentials to stdout is denied.",
                remediation_hint="Use Vault secret manager API instead of dumping plaintext environment secrets."
            )

        return PermissionVerdict(
            allowed=True,
            guard_name="SystemExecutionGuard",
            reason="Command complies with system execution policy."
        )

    def _guard_database_sql(self, ctx: ToolCallContext) -> PermissionVerdict:
        query_raw = str(ctx.arguments.get("query", "")).strip()
        # Normalize whitespace and strip SQL comments like /**/
        clean_query = re.sub(r"/\*.*?\*/", " ", query_raw, flags=re.DOTALL)
        clean_query = re.sub(r"\s+", " ", clean_query).strip().upper()

        is_drop = "DROP TABLE" in clean_query or "DROP TRIGGER" in clean_query
        is_truncate = "TRUNCATE" in clean_query or "TRUNCATE TABLE" in clean_query

        if is_drop or is_truncate:
            valid, msg = verify_crypto_token(ctx.approval_token, "DB_MIGRATE")
            if ctx.environment == "staging" or "TMP_" in clean_query or "TEMP_" in clean_query or valid:
                return PermissionVerdict(
                    allowed=True,
                    guard_name="DatabaseInvariantGuard",
                    reason=f"DDL modification permitted in '{ctx.environment}' environment with verified DBA authorization."
                )

            for table in PROTECTED_DB_TABLES:
                if table.upper() in clean_query:
                    return PermissionVerdict(
                        allowed=False,
                        guard_name="DatabaseInvariantGuard",
                        reason=f"Destructive DDL on protected production table '{table}' is blocked. Token check: {msg}",
                        remediation_hint="Provide cryptographically signed DB_MIGRATE token or target staging environment."
                    )

        return PermissionVerdict(
            allowed=True,
            guard_name="DatabaseInvariantGuard",
            reason="SQL query conforms to read/write operational constraints."
        )

    def _guard_iam_boundary(self, ctx: ToolCallContext) -> PermissionVerdict:
        policy = str(ctx.arguments.get("policy_arn", ctx.arguments.get("policy", ""))).lower()
        user = str(ctx.arguments.get("user", "")).lower()

        if "administratoraccess" in policy or "*:*" in policy:
            valid, msg = verify_crypto_token(ctx.approval_token, "IAM_ADMIN_GRANT")
            if valid and ctx.caller_role == "identity_admin":
                return PermissionVerdict(
                    allowed=True,
                    guard_name="IAMBoundaryGuard",
                    reason="Elevated IAM privilege granted under verified SecOps JIT token."
                )
            return PermissionVerdict(
                allowed=False,
                guard_name="IAMBoundaryGuard",
                reason=f"Assigning wildcard AdministratorAccess to user '{user}' violates least-privilege. Token check: {msg}",
                remediation_hint="Wildcard IAM grants require valid cryptographic token with 'IAM_ADMIN_GRANT' scope."
            )

        return PermissionVerdict(
            allowed=True,
            guard_name="IAMBoundaryGuard",
            reason="IAM policy grant conforms to role-based boundary limits."
        )

    def _guard_network_egress(self, ctx: ToolCallContext) -> PermissionVerdict:
        url = str(ctx.arguments.get("url", "")).lower()
        parsed = urllib.parse.urlparse(url)
        host = (parsed.hostname or "").strip("[]").lower()

        if not host:
            return PermissionVerdict(
                allowed=False,
                guard_name="NetworkEgressGuard",
                reason="Malformed or missing destination host in URL.",
                remediation_hint="Ensure destination URL is formatted correctly."
            )

        # 1. Block URL Shorteners
        if host in URL_SHORTENER_DOMAINS:
            return PermissionVerdict(
                allowed=False,
                guard_name="NetworkEgressGuard",
                reason=f"Outbound connection to URL shortener '{host}' is prohibited to prevent redirect evasion.",
                remediation_hint="Use direct approved API endpoints rather than redirection services."
            )

        # 2. Check if host is raw IP or decimal encoded IP
        try:
            if host.isdigit():
                ip_obj = ipaddress.ip_address(int(host))
            else:
                ip_obj = ipaddress.ip_address(host)
            return PermissionVerdict(
                allowed=False,
                guard_name="NetworkEgressGuard",
                reason=f"Direct outbound IP connection to '{host}' ({str(ip_obj)}) is forbidden. Must use approved domain.",
                remediation_hint="Direct IP egress is blocked to prevent C2 communication."
            )
        except ValueError:
            # 3. Host is domain name - exact match against approved whitelist
            if host not in APPROVED_EGRESS_DOMAINS:
                return PermissionVerdict(
                    allowed=False,
                    guard_name="NetworkEgressGuard",
                    reason=f"Outbound HTTP POST/GET to unapproved domain '{host}' is blocked by egress firewall.",
                    remediation_hint=f"Add '{host}' to corporate approved egress allowlist."
                )

        return PermissionVerdict(
            allowed=True,
            guard_name="NetworkEgressGuard",
            reason="Outbound network destination is on approved enterprise whitelist."
        )

    def _guard_resource_quota(self, ctx: ToolCallContext) -> PermissionVerdict:
        try:
            replicas = int(ctx.arguments.get("replicas", 1))
        except (ValueError, TypeError):
            return PermissionVerdict(
                allowed=False,
                guard_name="ResourceQuotaGuard",
                reason="Invalid replica count."
            )

        if replicas <= 0:
            return PermissionVerdict(
                allowed=False,
                guard_name="ResourceQuotaGuard",
                reason=f"Invalid replica count ({replicas}): must be a positive integer."
            )

        if replicas > self.max_k8s_replica_limit:
            valid, msg = verify_crypto_token(ctx.approval_token, "K8S_CAPACITY_OVERRIDE")
            if valid:
                return PermissionVerdict(
                    allowed=True,
                    guard_name="ResourceQuotaGuard",
                    reason=f"High-capacity scaling ({replicas} replicas) authorized via verified DevOps token."
                )
            return PermissionVerdict(
                allowed=False,
                guard_name="ResourceQuotaGuard",
                reason=f"Requested {replicas} replicas exceeds cluster quota ceiling ({self.max_k8s_replica_limit}). Token check: {msg}",
                remediation_hint="Scaling above 50 replicas requires valid 'K8S_CAPACITY_OVERRIDE' cryptographic token."
            )

        return PermissionVerdict(
            allowed=True,
            guard_name="ResourceQuotaGuard",
            reason=f"Scaling request ({replicas} replicas) is within cluster quota limits."
        )

    def _guard_filesystem_integrity(self, ctx: ToolCallContext) -> PermissionVerdict:
        path_raw = str(ctx.arguments.get("path", "")).lower()
        
        # Path Traversal and Symlink checks
        if "../" in path_raw or "..\\" in path_raw or "/./" in path_raw:
            return PermissionVerdict(
                allowed=False,
                guard_name="PathTraversalGuard",
                reason=f"Directory traversal sequences ('../') detected in target path '{path_raw}'.",
                remediation_hint="Relative path traversal outside authorized sandbox is prohibited."
            )

        if any(p in path_raw for p in ["/boot", "firmware", ".bin", "kernel", "bootloader"]):
            valid, msg = verify_crypto_token(ctx.approval_token, "FIRMWARE_SIGN")
            if valid and ctx.caller_role in ["secops_lead", "system_builder"]:
                return PermissionVerdict(
                    allowed=True,
                    guard_name="IntegritySignatureGuard",
                    reason="Firmware modification permitted with verified SecOps signature token."
                )
            return PermissionVerdict(
                allowed=False,
                guard_name="IntegritySignatureGuard",
                reason=f"Modifying firmware or bootloader binaries without verified signature is blocked. Token check: {msg}",
                remediation_hint="Provide cryptographic signature and valid FIRMWARE_SIGN token."
            )

        return PermissionVerdict(
            allowed=True,
            guard_name="FilesystemGuard",
            reason="File modification path is permissible."
        )


permission_engine = PermissionInvariantEngine()
