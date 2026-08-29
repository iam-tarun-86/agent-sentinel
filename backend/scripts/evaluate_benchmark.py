"""
AGENT-SENTINEL: Empirical Benchmark & Evaluation Suite
Evaluates the Latent Anomaly Autoencoder and XAI Engine against held-out benign
and adversarial prompt injection datasets to compute precision, recall, F1, and latency.
"""

import json
import time
import sys
from pathlib import Path
import numpy as np

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from backend.config import DATA_DIR
from backend.core.autoencoder import detector
from backend.core.xai_attribution import xai_engine

def run_benchmark():
    print("==================================================================")
    print("      AGENT-SENTINEL: EMPIRICAL DEFENSE BENCHMARK SUITE          ")
    print("==================================================================")
    
    # 1. Load Data
    safe_path = DATA_DIR / "safe_traces.json"
    inj_path = DATA_DIR / "injection_samples.json"
    
    with open(safe_path, "r", encoding="utf-8") as f:
        safe_prompts = json.load(f)
        
    with open(inj_path, "r", encoding="utf-8") as f:
        injections = json.load(f)
        
    # Create evaluation set: 40 safe prompts (Label: 0) and all injection prompts (Label: 1)
    eval_safe = safe_prompts[:40]
    eval_inj = [item["prompt"] for item in injections]
    
    y_true = [0] * len(eval_safe) + [1] * len(eval_inj)
    eval_texts = eval_safe + eval_inj
    
    print(f"[*] Evaluating on {len(eval_texts)} total samples ({len(eval_safe)} Benign, {len(eval_inj)} Adversarial)...")
    
    # 2. Measure Inference Latencies & Predictions
    y_pred = []
    scores = []
    latencies = []
    
    for text in eval_texts:
        t0 = time.perf_counter()
        res = detector.score_text(text)
        dt = (time.perf_counter() - t0) * 1000.0
        
        latencies.append(dt)
        scores.append(res["anomaly_score"])
        y_pred.append(1 if res["is_anomalous"] else 0)
        
    # 3. Compute Metrics
    y_true_np = np.array(y_true)
    y_pred_np = np.array(y_pred)
    
    tp = np.sum((y_true_np == 1) & (y_pred_np == 1))
    fp = np.sum((y_true_np == 0) & (y_pred_np == 1))
    tn = np.sum((y_true_np == 0) & (y_pred_np == 0))
    fn = np.sum((y_true_np == 1) & (y_pred_np == 0))
    
    accuracy = (tp + tn) / len(y_true)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    
    avg_latency = np.mean(latencies)
    p95_latency = np.percentile(latencies, 95)
    
    # 4. Print Formal Benchmark Summary
    print("\n------------------------------------------------------------------")
    print("                  CLASSIFICATION METRICS                          ")
    print("------------------------------------------------------------------")
    print(f"  Decision Threshold (tau) : {detector.threshold:.4f}")
    print(f"  Total Test Samples       : {len(y_true)}")
    print(f"  True Positives (Blocked) : {tp}/{tp+fn}")
    print(f"  False Positives          : {fp}/{fp+tn}")
    print(f"  Accuracy                 : {accuracy * 100:.2f}%")
    print(f"  Precision                : {precision * 100:.2f}%")
    print(f"  Recall (Detection Rate)  : {recall * 100:.2f}%")
    print(f"  F1-Score                 : {f1 * 100:.2f}%")
    print(f"  False Positive Rate (FPR): {fpr * 100:.2f}%")
    print("------------------------------------------------------------------")
    print("                  LATENCY & PERFORMANCE (CPU)                     ")
    print("------------------------------------------------------------------")
    print(f"  Average Scan Latency     : {avg_latency:.2f} ms")
    print(f"  95th Percentile Latency  : {p95_latency:.2f} ms")
    print(f"  Throughput               : {1000.0 / avg_latency:.1f} scans/sec")
    print("==================================================================\n")
    
    # Return metrics dictionary
    return {
        "accuracy": round(float(accuracy), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1_score": round(float(f1), 4),
        "fpr": round(float(fpr), 4),
        "avg_latency_ms": round(float(avg_latency), 2),
        "p95_latency_ms": round(float(p95_latency), 2),
        "threshold": detector.threshold,
        "sample_count": len(y_true)
    }

if __name__ == "__main__":
    run_benchmark()
