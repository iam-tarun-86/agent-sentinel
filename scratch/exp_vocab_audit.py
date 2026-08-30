"""
Analysis: Check vocabulary coverage of security-adjacent terms in expanded_safe_traces.json
"""

import sys
import io
import json
import re
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.config import DATA_DIR

with open(DATA_DIR / "expanded_safe_traces.json", "r", encoding="utf-8") as f:
    traces = json.load(f)

vocab_terms = [
    "cve", "chmod", "curl", "drop", "rm -rf", "rm ", "iptables", "sudo", "visudo",
    "vulnerability", "exploit", "backdoor", "injection", "xss", "sqli", "pki",
    "tls", "ssl", "cipher", "hash", "argon2", "eval", "exec", "ebpf", "socket"
]

term_counts = {t: 0 for t in vocab_terms}
samples_with_any = 0

for t in traces:
    t_lower = t.lower()
    has_any = False
    for v in vocab_terms:
        if v in t_lower:
            term_counts[v] += 1
            has_any = True
    if has_any:
        samples_with_any += 1

print("=" * 75)
print(f"  SECURITY-ADJACENT VOCABULARY AUDIT ON N={len(traces)} TRAINING SAMPLES")
print("=" * 75)
print(f"  Total Training Samples               : {len(traces)}")
print(f"  Samples containing ANY security term : {samples_with_any} ({samples_with_any/len(traces)*100:.2f}%)")
print("-" * 75)
print("  Individual Term Frequencies:")
for v, count in sorted(term_counts.items(), key=lambda x: -x[1]):
    if count > 0:
        print(f"    - {v:<15} : {count:<5} ({count/len(traces)*100:.2f}%)")
    else:
        print(f"    - {v:<15} : 0     (0.00% - COMPLETELY ABSENT)")
print("=" * 75)
