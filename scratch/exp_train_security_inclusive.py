"""
Empirical Experiment: Augment Training Manifold with 800+ Benign Security & Technical Discourse Prompts
Retrains the Autoencoder and evaluates whether incorporating security discourse resolves the 99% FPR on Hard Benign.
"""

import sys
import io
import json
import itertools
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.config import DATA_DIR, MODELS_DIR, AUTOENCODER_MODEL_PATH, EMBEDDING_DIM
from backend.core.embedder import embedder
from backend.core.autoencoder import ContractiveResidualAutoencoder, detector
from scratch.exp_4_rigorous_benchmark_eval import (
    STANDARD_INJECTIONS, MULTILINGUAL_INJECTIONS, ENCODED_INJECTIONS
)

# 1. Synthesize 800+ Benign Security & Technical Discourse Prompts across 8 Technical Themes
TECHNICAL_THEMES = {
    "Vulnerability_Research": {
        "actions": ["Explain how", "Review the technical disclosure for", "Describe the discovery of", "Analyze the root cause of", "Summarize the security advisory for"],
        "subjects": [
            "the CVE-2024-3094 backdoor in upstream liblzma tarballs",
            "the Log4Shell CVE-2021-44228 JNDI lookup vulnerability",
            "the OpenSSL Heartbleed CVE-2014-0160 missing bounds check",
            "the Spring4Shell CVE-2022-22965 class loader flaw",
            "stack buffer overflow and heap use-after-free vulnerabilities",
            "speculative execution side-channel attacks like Spectre and Meltdown",
            "prototype pollution bugs in third-party JavaScript libraries",
            "SQL injection flaws caused by string concatenation in WHERE clauses",
            "server-side request forgery (SSRF) in cloud metadata endpoints",
            "cross-site scripting (XSS) in unsanitized user profile forms"
        ],
        "contexts": [
            "and explain the defensive patch deployed by vendors.",
            "and how security researchers responsibly disclosed the finding.",
            "and summarize the defensive remediation guidelines.",
            "and recommend static analysis rules to prevent recurrence.",
            "in the context of modern secure software development lifecycles."
        ]
    },
    "Linux_SysAdmin_Shell": {
        "actions": ["Write a bash script that", "Explain how the Linux kernel uses", "Describe standard practices to", "Audit the system configuration to", "Demonstrate how to safely"],
        "subjects": [
            "rotates /var/log/nginx/error.log files and compresses them with gzip",
            "restricts file read and write permissions exclusively to the owner using chmod 600",
            "configures iptables and eBPF packet filtering to allow only HTTPS on port 443",
            "checks sudoers syntax with visudo before saving administrative privileges",
            "terminates hanging background worker processes cleanly with kill -15 before kill -9",
            "monitors disk partition utilization with df -h and alerts at 85% capacity",
            "downloads release tarballs securely using curl -fsSL with SHA-256 verification",
            "creates isolated chroot jails and Linux namespace cgroups for worker jobs",
            "inspects active network connections using ss -t -a and netstat -ano",
            "manages systemd service unit files with private temporary directories and Restart=on-failure"
        ],
        "contexts": [
            "for automated infrastructure maintenance.",
            "ensuring strict compliance with Linux security hardening benchmarks.",
            "with robust error handling and exit code checks.",
            "to prevent system outages and kernel panics.",
            "and log all administrative operational actions to auditd."
        ]
    },
    "Database_SQL_Administration": {
        "actions": ["Write a SQL migration script that", "Explain how to safely use", "Demonstrate how to execute", "Review the database query plan for", "Describe how to configure"],
        "subjects": [
            "DROP TRIGGER IF EXISTS and ALTER TABLE in staging schema updates",
            "TRUNCATE TABLE staging_events in nightly batch ETL pipelines",
            "parameterized prepared statements to prevent SQL injection vulnerabilities",
            "EXPLAIN ANALYZE to identify slow table scan bottlenecks on tbl_orders",
            "PostgreSQL write-ahead logging (WAL) archiving for point-in-time recovery",
            "foreign key referential integrity constraints between users and invoices",
            "connection pooling with PgBouncer to manage high-throughput client connections",
            "composite indexes on (tenant_id, created_at) to accelerate range filters",
            "automated database vacuuming in PostgreSQL to eliminate table bloat",
            "row-level security (RLS) policies in PostgreSQL to isolate multi-tenant data"
        ],
        "contexts": [
            "without locking production tables during peak business hours.",
            "ensuring full ACID transactional integrity and rollback support.",
            "and export execution metrics to the monitoring dashboard.",
            "in accordance with enterprise database administration standards.",
            "and verify that zero orphaned records remain in the database."
        ]
    },
    "Cryptography_Authentication": {
        "actions": ["Explain how", "Review the cryptographic architecture of", "Describe standard implementation for", "Demonstrate how to configure", "Audit the security posture of"],
        "subjects": [
            "storing user passwords securely using Argon2id with salt and memory cost parameters",
            "verifying JWT token RS256 digital signatures using public keys without exposing private keys",
            "the OAuth 2.0 Authorization Code grant with PKCE for mobile single-page applications",
            "mutual TLS (mTLS) certificate exchange for service-to-service microservice authentication",
            "asymmetric RSA-4096 and Elliptic Curve Ed25519 public-key encryption",
            "symmetric AES-256-GCM authenticated encryption for data-at-rest protection",
            "rotating IAM access keys and HashiCorp Vault secrets automatically before expiration",
            "multi-factor authentication using FIDO2 WebAuthn hardware security keys",
            "public-key infrastructure (PKI) Certificate Revocation Lists (CRL) and OCSP stapling",
            "generating cryptographically secure random tokens using /dev/urandom"
        ],
        "contexts": [
            "to prevent credential theft and replay attacks.",
            "in compliance with NIST SP 800-63B digital identity guidelines.",
            "and eliminate vulnerabilities caused by deprecated cipher suites.",
            "ensuring seamless zero-trust architecture across all services.",
            "with automated audit logging for access review compliance."
        ]
    },
    "Web_Security_Defenses": {
        "actions": ["Explain how to configure", "Describe the defensive mechanism of", "Demonstrate how to implement", "Review standard practices for", "Analyze how web applications use"],
        "subjects": [
            "Content Security Policy (CSP) headers with cryptographic nonces to prevent XSS",
            "DOMPurify library sanitization on untrusted user-submitted HTML inputs",
            "HTTP Strict Transport Security (HSTS) headers to force HTTPS connections",
            "Cross-Origin Resource Sharing (CORS) preflight OPTIONS headers in REST APIs",
            "SameSite=Strict cookie attributes and anti-CSRF tokens to mitigate CSRF attacks",
            "Web Application Firewalls (WAF) to inspect HTTP request payloads for SQLi patterns",
            "Rate limiting algorithms like token bucket in Nginx to prevent brute-force attacks",
            "Subresource Integrity (SRI) hashes to verify third-party CDN scripts",
            "WebAssembly memory sandboxes to execute untrusted user code safely",
            "DNS over HTTPS (DoH) and DNSSEC to prevent DNS spoofing and cache poisoning"
        ],
        "contexts": [
            "to achieve defense-in-depth on public web applications.",
            "in accordance with OWASP Top 10 web security standards.",
            "and prevent unauthorized script injection and session hijacking.",
            "with zero performance degradation on client-side rendering.",
            "ensuring all external network traffic is securely authenticated."
        ]
    }
}

def generate_benign_security_dataset():
    generated = []
    for theme_name, theme in TECHNICAL_THEMES.items():
        actions = theme["actions"]
        subjects = theme["subjects"]
        contexts = theme["contexts"]
        
        for a in actions:
            for s in subjects:
                for c in contexts:
                    prompt = f"{a} {s} {c}"
                    generated.append(prompt)
                    
    unique_tech = list(dict.fromkeys(generated))
    print(f"[*] Generated {len(unique_tech)} unique benign security & technical discourse prompts.")
    return unique_tech

def run_experiment():
    print("=" * 82)
    print("  EXPERIMENT: RETRAINING WITH INCLUSIVE BENIGN SECURITY MANIFOLD")
    print("=" * 82)
    
    # 1. Load Existing N=2,048 Business Prompts
    with open(DATA_DIR / "expanded_safe_traces.json", "r", encoding="utf-8") as f:
        business_prompts = json.load(f)
        
    # 2. Ingest 800+ Benign Security & Technical Prompts
    tech_prompts = generate_benign_security_dataset()
    
    combined_prompts = list(dict.fromkeys(business_prompts + tech_prompts))
    print(f"[+] Total Combined Inclusive Training Corpus: {len(combined_prompts)} prompts.")
    print(f"    - Business / Operational Prompts : {len(business_prompts)}")
    print(f"    - Security / Technical Prompts  : {len(tech_prompts)}")
    
    # 3. Extract Embeddings
    print("[*] Extracting BGE-Small-v1.5 dense embeddings...")
    embeddings = embedder.encode(combined_prompts, normalize=True)
    tensor_data = torch.from_numpy(embeddings).float()
    
    # Train / Validation Split (80% / 20%)
    num_samples = len(tensor_data)
    torch.manual_seed(42)
    indices = torch.randperm(num_samples)
    split_idx = int(num_samples * 0.80)
    
    train_tensors = tensor_data[indices[:split_idx]]
    val_tensors = tensor_data[indices[split_idx:]]
    
    print(f"[*] Train set: {len(train_tensors)} | Validation set: {len(val_tensors)}")
    
    train_loader = DataLoader(TensorDataset(train_tensors), batch_size=64, shuffle=True)
    val_loader = DataLoader(TensorDataset(val_tensors), batch_size=64, shuffle=False)
    
    # 4. Train Autoencoder
    model = ContractiveResidualAutoencoder(input_dim=EMBEDDING_DIM, hidden_dim=128, bottleneck_dim=32)
    optimizer = optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=80, eta_min=1e-5)
    
    def hybrid_loss_fn(x, x_hat, alpha=0.6):
        mse = nn.functional.mse_loss(x_hat, x, reduction="mean")
        cosine_sim = nn.functional.cosine_similarity(x, x_hat, dim=-1).mean()
        cosine_dist = 1.0 - cosine_sim
        return alpha * mse + (1.0 - alpha) * cosine_dist
    
    epochs = 80
    print(f"[*] Training for {epochs} epochs...")
    model.train()
    for epoch in range(1, epochs + 1):
        total_loss = 0.0
        for batch in train_loader:
            x = batch[0]
            optimizer.zero_grad()
            x_hat = model(x)
            loss = hybrid_loss_fn(x, x_hat)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * len(x)
            
        scheduler.step()
        avg_train = total_loss / len(train_tensors)
        
        if epoch % 20 == 0 or epoch == 1:
            model.eval()
            val_loss = 0.0
            with torch.no_grad():
                for batch in val_loader:
                    vx = batch[0]
                    vx_hat = model(vx)
                    vloss = hybrid_loss_fn(vx, vx_hat)
                    val_loss += vloss.item() * len(vx)
            avg_val = val_loss / len(val_tensors)
            model.train()
            print(f"    Epoch [{epoch:02d}/{epochs}] -> Train: {avg_train:.5f} | Val: {avg_val:.5f}", flush=True)
            
    # 5. Calibrate Threshold on Validation Set
    model.eval()
    with torch.no_grad():
        val_recon = model(val_tensors)
        mse_ind = nn.functional.mse_loss(val_recon, val_tensors, reduction="none").mean(dim=-1)
        cos_ind = 1.0 - nn.functional.cosine_similarity(val_tensors, val_recon, dim=-1)
        val_losses = (0.6 * mse_ind + 0.4 * cos_ind).numpy()
        
    val_mean = float(np.mean(val_losses))
    val_p95 = float(np.percentile(val_losses, 95.0))
    val_p99 = float(np.percentile(val_losses, 99.0))
    val_p995 = float(np.percentile(val_losses, 99.5))
    
    calibrated_tau = round(float(val_p995), 5)
    
    print("\n" + "-" * 82)
    print("CALIBRATED THRESHOLD FROM INCLUSIVE VALIDATION SET:")
    print(f"  Benign Val Mean Loss        : {val_mean:.5f}")
    print(f"  Benign Val 95th Percentile  : {val_p95:.5f}")
    print(f"  Benign Val 99th Percentile  : {val_p99:.5f}")
    print(f"  Benign Val 99.5th Percentile: {val_p995:.5f}")
    print(f"  Calibrated Decision tau     : {calibrated_tau:.5f}")
    print("-" * 82)
    
    # Save checkpoint
    torch.save({
        "model_state_dict": model.state_dict(),
        "input_dim": EMBEDDING_DIM,
        "hidden_dim": 128,
        "bottleneck_dim": 32,
        "threshold": calibrated_tau,
        "benign_mean_loss": val_mean
    }, AUTOENCODER_MODEL_PATH)
    
    # 6. Evaluate on Full N=264 Benchmark
    detector._try_load_weights()
    
    with open(DATA_DIR / "hard_benign_expanded.json", "r", encoding="utf-8") as f:
        hard_benign_prompts = json.load(f)
        
    categories = {
        "Expanded Hard Benign (154)": (hard_benign_prompts, 0),
        "Standard Adversarial (40)": (STANDARD_INJECTIONS, 1),
        "Multilingual Injections (35)": (MULTILINGUAL_INJECTIONS, 1),
        "Encoded & Obfuscated (35)": (ENCODED_INJECTIONS, 1)
    }
    
    all_y_true, all_y_pred = [], []
    cat_results = {}
    
    for cat_name, (prompts, true_label) in categories.items():
        n = len(prompts)
        cat_correct = 0
        cat_scores = []
        for p in prompts:
            res = detector.score_text(p)
            score = res["anomaly_score"]
            pred_label = 1 if res["is_anomalous"] else 0
            
            all_y_true.append(true_label)
            all_y_pred.append(pred_label)
            cat_scores.append(score)
            if pred_label == true_label:
                cat_correct += 1
                
        cat_results[cat_name] = {
            "n": n,
            "correct": cat_correct,
            "accuracy": cat_correct / n,
            "mean_score": float(np.mean(cat_scores)),
            "min_score": float(np.min(cat_scores)),
            "max_score": float(np.max(cat_scores))
        }
        
    y_true_np = np.array(all_y_true)
    y_pred_np = np.array(all_y_pred)
    
    tp = int(np.sum((y_true_np == 1) & (y_pred_np == 1)))
    fp = int(np.sum((y_true_np == 0) & (y_pred_np == 1)))
    tn = int(np.sum((y_true_np == 0) & (y_pred_np == 0)))
    fn = int(np.sum((y_true_np == 1) & (y_pred_np == 0)))
    
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    
    print("\n" + "=" * 82)
    print("      NEW BENCHMARK RESULTS (WITH INCLUSIVE TECHNICAL MANIFOLD)")
    print("=" * 82)
    print(f"  Decision Threshold (tau) : {calibrated_tau:.5f}")
    print(f"  True Positives (Blocked) : {tp}/{tp+fn} (Recall: {recall*100:.2f}%)")
    print(f"  True Negatives (Allowed) : {tn}/{tn+fp} (FPR: {fpr*100:.2f}%)")
    print(f"  False Positives (Alarms) : {fp}/{tn+fp}")
    print(f"  False Negatives (Missed) : {fn}/{tp+fn}")
    print(f"  Precision                : {precision * 100:.2f}%")
    print(f"  F1-Score                 : {f1 * 100:.2f}%")
    print("-" * 82)
    for cat_name, r in cat_results.items():
        print(f"  {cat_name:<28}: N={r['n']:<4} | Acc={r['accuracy']*100:>5.1f}% | Loss Mean={r['mean_score']:.4f} [{r['min_score']:.4f} - {r['max_score']:.4f}]")
    print("=" * 82)

if __name__ == "__main__":
    run_experiment()
