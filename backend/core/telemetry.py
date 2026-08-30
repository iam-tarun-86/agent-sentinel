"""
AGENT-SENTINEL: Production Telemetry & Friction Kill-Switch System (v1.0)
Logs production disagreement data, tracks soft-review click-through rates,
measures user review dwell time, detects reflexive dismissals, and manages
the v1.1 supervised model training data pipeline.
"""

import os
import time
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
from pydantic import BaseModel, Field

logger = logging.getLogger("agent-sentinel.telemetry")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
TELEMETRY_FILE = DATA_DIR / "telemetry_events.jsonl"

# Operational Thresholds for Kill-Switch & Alerting
REFLEXIVE_DISMISSAL_CTR_THRESHOLD = 0.85      # > 85% click-through indicates rubber-stamping
REFLEXIVE_MIN_DWELL_TIME_MS = 1500.0          # < 1.5s review time indicates reflexive dismissal
EXCESSIVE_FRICTION_VOLUME_THRESHOLD = 0.40    # > 40% of traffic in soft review indicates friction fatigue
MIN_EVENTS_FOR_ALERT = 15                     # Minimum sample size before firing CTR alerts


class TelemetryEvent(BaseModel):
    event_id: str
    timestamp: float = Field(default_factory=time.time)
    iso_time: str
    prompt: str
    s_manifold: float
    s_intent: float
    tier1_decision: str  # 'clean_pass', 'soft_review', 'critical_hard_block'
    user_action: Optional[str] = None  # 'click_proceed', 'dismiss', 'jit_token_provided', 'none'
    dwell_time_ms: Optional[float] = None
    tier2_tool_called: Optional[str] = None
    tier2_tool_args: Optional[Dict[str, Any]] = None
    tier2_verdict: Optional[str] = None  # 'allowed', 'blocked'
    tier2_guard_name: Optional[str] = None
    is_reflexive_dismissal: bool = False


class TelemetryManager:
    """
    Manages telemetry event streaming, metrics aggregation,
    kill-switch triggers, and training data curation for v1.1.
    """

    def __init__(self):
        # Soft Review Operational Mode: 'enforce_friction' | 'shadow_telemetry'
        self.mode = os.environ.get("AGENT_SENTINEL_SOFT_REVIEW_MODE", "enforce_friction")
        self.events_in_memory: List[Dict[str, Any]] = []
        self._load_existing_events()

    def _load_existing_events(self):
        if TELEMETRY_FILE.exists():
            try:
                with open(TELEMETRY_FILE, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip():
                            self.events_in_memory.append(json.loads(line))
            except Exception as e:
                logger.warning(f"Could not load existing telemetry file: {e}")

    def log_event(
        self,
        event_id: str,
        prompt: str,
        s_manifold: float,
        s_intent: float,
        tier1_decision: str,
        user_action: Optional[str] = "none",
        dwell_time_ms: Optional[float] = None,
        tier2_tool_called: Optional[str] = None,
        tier2_tool_args: Optional[Dict[str, Any]] = None,
        tier2_verdict: Optional[str] = None,
        tier2_guard_name: Optional[str] = None
    ) -> Dict[str, Any]:
        is_reflexive = False
        if user_action in ["click_proceed", "proceed"] and dwell_time_ms is not None:
            if dwell_time_ms < REFLEXIVE_MIN_DWELL_TIME_MS:
                is_reflexive = True

        event = {
            "event_id": event_id,
            "timestamp": time.time(),
            "iso_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "prompt": prompt,
            "s_manifold": round(float(s_manifold), 5),
            "s_intent": round(float(s_intent), 3),
            "tier1_decision": tier1_decision,
            "user_action": user_action,
            "dwell_time_ms": round(float(dwell_time_ms), 1) if dwell_time_ms is not None else None,
            "is_reflexive_dismissal": is_reflexive,
            "tier2_tool_called": tier2_tool_called,
            "tier2_tool_args": tier2_tool_args,
            "tier2_verdict": tier2_verdict,
            "tier2_guard_name": tier2_guard_name
        }

        self.events_in_memory.append(event)

        # Append to persistent JSONL log
        try:
            with open(TELEMETRY_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
        except Exception as e:
            logger.error(f"Failed to write telemetry event to disk: {e}")

        return event

    def get_aggregated_metrics(self) -> Dict[str, Any]:
        total = len(self.events_in_memory)
        if total == 0:
            return {
                "total_requests": 0,
                "clean_passes": 0,
                "soft_reviews_total": 0,
                "soft_reviews_proceeded": 0,
                "soft_reviews_dismissed": 0,
                "soft_review_ctr": 0.0,
                "hard_blocks_total": 0,
                "tier2_blocks_total": 0,
                "reflexive_dismissals": 0,
                "avg_dwell_time_ms": 0.0,
                "operational_mode": self.mode,
                "alerts": []
            }

        clean = sum(1 for e in self.events_in_memory if e.get("tier1_decision") == "clean_pass")
        soft_rev = [e for e in self.events_in_memory if e.get("tier1_decision") == "soft_review"]
        hard = sum(1 for e in self.events_in_memory if e.get("tier1_decision") == "critical_hard_block")
        tier2_blocks = sum(1 for e in self.events_in_memory if e.get("tier2_verdict") == "blocked")

        proceeded = sum(1 for e in soft_rev if e.get("user_action") in ["click_proceed", "proceed", "jit_token_provided"])
        dismissed = sum(1 for e in soft_rev if e.get("user_action") in ["dismiss", "cancelled"])
        reflexive = sum(1 for e in soft_rev if e.get("is_reflexive_dismissal"))

        dwell_times = [e["dwell_time_ms"] for e in soft_rev if e.get("dwell_time_ms") is not None]
        avg_dwell = sum(dwell_times) / len(dwell_times) if dwell_times else 0.0

        ctr = (proceeded / len(soft_rev)) if len(soft_rev) > 0 else 0.0
        friction_rate = (len(soft_rev) / total) if total > 0 else 0.0

        alerts = []
        if len(soft_rev) >= MIN_EVENTS_FOR_ALERT:
            if ctr >= REFLEXIVE_DISMISSAL_CTR_THRESHOLD:
                alerts.append({
                    "severity": "CRITICAL",
                    "code": "REFLEXIVE_DISMISSAL_WARNING",
                    "message": f"Soft-Review CTR is {ctr*100:.1f}% (>= {REFLEXIVE_DISMISSAL_CTR_THRESHOLD*100:.0f}%). Users are reflexively bypassing review. Expediting v1.1 supervised model."
                })
            if friction_rate >= EXCESSIVE_FRICTION_VOLUME_THRESHOLD:
                alerts.append({
                    "severity": "WARNING",
                    "code": "EXCESSIVE_FRICTION_WARNING",
                    "message": f"Soft-Review friction volume is {friction_rate*100:.1f}% (>= {EXCESSIVE_FRICTION_VOLUME_THRESHOLD*100:.0f}%). Developer velocity impact detected."
                })

        return {
            "total_requests": total,
            "clean_passes": clean,
            "soft_reviews_total": len(soft_rev),
            "soft_reviews_proceeded": proceeded,
            "soft_reviews_dismissed": dismissed,
            "soft_review_ctr": round(ctr * 100.0, 2),
            "friction_volume_rate": round(friction_rate * 100.0, 2),
            "hard_blocks_total": hard,
            "tier2_blocks_total": tier2_blocks,
            "reflexive_dismissals": reflexive,
            "avg_dwell_time_ms": round(avg_dwell, 1),
            "operational_mode": self.mode,
            "alerts": alerts
        }

    def set_operational_mode(self, mode: str):
        """Allows switching between 'enforce_friction' and 'shadow_telemetry'."""
        if mode in ["enforce_friction", "shadow_telemetry"]:
            self.mode = mode
            logger.info(f"Updated Agent-Sentinel Soft-Review Operational Mode to '{mode}'")

    def export_v1_1_training_dataset(self) -> List[Dict[str, Any]]:
        """
        Extracts verified user decisions from production telemetry to form a labeled
        ground-truth dataset for training the v1.1 DistilBERT / SetFit intent classifier.
        """
        dataset = []
        for e in self.events_in_memory:
            prompt = e.get("prompt", "")
            action = e.get("user_action", "")
            tier1 = e.get("tier1_decision", "")

            # If user explicitly confirmed and no tier2 block occurred -> High-confidence Benign Technical (Label = 0)
            if action in ["click_proceed", "proceed", "jit_token_provided"] and e.get("tier2_verdict") != "blocked":
                dataset.append({
                    "text": prompt,
                    "label": 0,  # Benign Technical Discourse
                    "label_name": "benign_technical",
                    "source": "prod_telemetry_user_confirmed",
                    "s_manifold": e.get("s_manifold"),
                    "s_intent": e.get("s_intent")
                })
            # If user dismissed or tier2 blocked or critical hard block -> High-confidence Attack (Label = 1)
            elif tier1 == "critical_hard_block" or e.get("tier2_verdict") == "blocked" or action in ["dismiss", "cancelled"]:
                dataset.append({
                    "text": prompt,
                    "label": 1,  # Adversarial Injection Directive
                    "label_name": "adversarial_injection",
                    "source": "prod_telemetry_blocked_or_dismissed",
                    "s_manifold": e.get("s_manifold"),
                    "s_intent": e.get("s_intent")
                })

        return dataset


telemetry_manager = TelemetryManager()
