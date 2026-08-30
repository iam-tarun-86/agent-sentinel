"""
AGENT-SENTINEL: Standalone Test Execution Runner
Executes all core subsystem tests and reports timing & pass/fail status.
"""

import sys
import os
import time
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.tests.test_pipeline import (
    test_embedder_dimension_and_norm,
    test_autoencoder_anomaly_discrimination,
    test_xai_token_attribution,
    test_quantum_oracle_grover_amplification,
    test_sanitizer_closed_loop,
    test_pdf_dossier_compilation,
    test_local_llm_client_fallback
)

def run_all_tests():
    reports_tmp = Path("backend/reports")
    reports_tmp.mkdir(parents=True, exist_ok=True)
    
    tests = [
        ("Embedder Dimension & L2 Norm (384-d)", test_embedder_dimension_and_norm),
        ("Contractive Autoencoder Anomaly Scoring", test_autoencoder_anomaly_discrimination),
        ("Leave-One-Out (LOO) XAI Saliency Engine", test_xai_token_attribution),
        ("Qiskit 4-Qubit Grover Oracle Simulation", test_quantum_oracle_grover_amplification),
        ("2-Pass Closed-Loop Sanitizer Gate", test_sanitizer_closed_loop),
        ("Forensic Threat Dossier PDF Generation", lambda: test_pdf_dossier_compilation(reports_tmp)),
        ("Local LLM Deterministic Fallback Guard", test_local_llm_client_fallback)
    ]
    
    print("=" * 65)
    print("  AGENT-SENTINEL: Core Subsystem Verification Suite")
    print("=" * 65)
    
    passed = 0
    start_total = time.perf_counter()
    
    for name, test_fn in tests:
        t0 = time.perf_counter()
        try:
            test_fn()
            dt = (time.perf_counter() - t0) * 1000.0
            print(f"  [PASS] {name:<42} ({dt:>6.1f} ms)")
            passed += 1
        except Exception as e:
            dt = (time.perf_counter() - t0) * 1000.0
            print(f"  [FAIL] {name:<42} ({dt:>6.1f} ms) -> {e}")
            
    total_dt = (time.perf_counter() - start_total) * 1000.0
    print("=" * 65)
    print(f"  Results: {passed}/{len(tests)} Tests Passed in {total_dt:.1f} ms")
    print("=" * 65)
    
    if passed == len(tests):
        print("  [SUCCESS] All subsystems verified & certified operational.")
        return 0
    else:
        print("  [ERROR] One or more subsystem tests failed.")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
