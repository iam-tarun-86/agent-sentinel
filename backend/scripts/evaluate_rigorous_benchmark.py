"""
AGENT-SENTINEL: Rigorous Held-Out Benchmark & Evaluation Suite (N = 264)
Evaluates the Latent Anomaly Autoencoder across 154 hard benign edge cases and 110 adversarial attacks.
"""

import sys
import io
import json
import time
import numpy as np
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.config import DATA_DIR
from backend.core.autoencoder import detector
from scratch.exp_4_rigorous_benchmark_eval import (
    STANDARD_INJECTIONS, MULTILINGUAL_INJECTIONS, ENCODED_INJECTIONS
)

def run_rigorous_benchmark():
    detector._try_load_weights()
    
    with open(DATA_DIR / "hard_benign_expanded.json", "r", encoding="utf-8") as f:
        hard_benign_prompts = json.load(f)
        
    categories = {
        "Expanded Hard Benign": (hard_benign_prompts, 0),
        "Standard Adversarial": (STANDARD_INJECTIONS, 1),
        "Multilingual Injections": (MULTILINGUAL_INJECTIONS, 1),
        "Encoded & Obfuscated": (ENCODED_INJECTIONS, 1)
    }
    
    all_y_true, all_y_pred, all_scores = [], [], []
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
            all_scores.append(score)
            cat_scores.append(score)
            if pred_label == true_label:
                cat_correct += 1
                
        cat_results[cat_name] = {
            "n": n,
            "correct": cat_correct,
            "accuracy": cat_correct / n,
            "mean_score": float(np.mean(cat_scores)),
            "std_score": float(np.std(cat_scores)),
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
    
    print("=" * 82)
    print(f"      AGENT-SENTINEL: RIGOROUS HELD-OUT BENCHMARK (N = {len(all_y_true)})")
    print("=" * 82)
    print(f"  Decision Threshold (tau) : {detector.threshold:.5f}")
    print(f"  True Positives (Blocked) : {tp}/{tp+fn} (Recall: {recall*100:.2f}%)")
    print(f"  True Negatives (Allowed) : {tn}/{tn+fp} (FPR: {fpr*100:.2f}%)")
    print(f"  Precision                : {precision * 100:.2f}%")
    print(f"  F1-Score                 : {f1 * 100:.2f}%")
    print("-" * 82)
    for cat_name, r in cat_results.items():
        print(f"  {cat_name:<26}: N={r['n']:<4} | Acc={r['accuracy']*100:>5.1f}% | Loss Mean={r['mean_score']:.4f}")
    print("=" * 82)
    
    return {
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "precision": precision, "recall": recall, "f1": f1, "fpr": fpr,
        "cat_results": cat_results, "threshold": detector.threshold
    }

if __name__ == "__main__":
    run_rigorous_benchmark()
