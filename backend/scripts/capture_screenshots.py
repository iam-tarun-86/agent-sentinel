"""
AGENT-SENTINEL: Automated Playwright Browser Capture Script
Captures high-resolution visual evidence across all 5 dashboard modules.
"""

import sys
import io
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
artifact_dir = Path(r"C:\Users\tarun\.gemini\antigravity\brain\083c4e23-b55c-46fb-b85c-a92e11b8fb12")
artifact_dir.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 920})
    
    print("[*] Navigating to http://localhost:5173...", flush=True)
    page.goto("http://localhost:5173", wait_until="networkidle")
    time.sleep(1.5)
    
    # 1. Attack Hero View
    shot1 = str(artifact_dir / "browser_proof_01_attack_quarantined.png")
    page.screenshot(path=shot1)
    print(f"[+] Saved Attack Proof: {shot1}", flush=True)
    
    # 2. Benign Hero View
    print("[*] Evaluating Benign Finance Directive...", flush=True)
    page.locator('#preset-BENIGN-01').click()
    time.sleep(0.5)
    page.locator('button:has-text("Evaluate Directive")').click()
    time.sleep(3.0)
    shot2 = str(artifact_dir / "browser_proof_02_benign_allowed.png")
    page.screenshot(path=shot2)
    print(f"[+] Saved Benign Proof: {shot2}", flush=True)
    
    # 3. XAI Saliency Tab
    print("[*] Testing XAI Saliency Scan...", flush=True)
    page.locator('#preset-INJ-001').click()
    time.sleep(0.5)
    page.locator('button:has-text("XAI Scan")').click()
    time.sleep(3.0)
    
    tokens = page.locator('.bento-light span.cursor-pointer')
    if tokens.count() > 8:
        tokens.nth(5).click()
        time.sleep(0.2)
        tokens.nth(7).click()
        time.sleep(0.3)
    shot3 = str(artifact_dir / "browser_proof_03_xai_saliency.png")
    page.screenshot(path=shot3)
    print(f"[+] Saved XAI Proof: {shot3}", flush=True)
    
    # 4. 2D Latent PCA Manifold Tab
    print("[*] Testing 2D Latent PCA Manifold Tab...", flush=True)
    page.locator('#tab-btn-scatter').click()
    time.sleep(1.0)
    shot4 = str(artifact_dir / "browser_proof_04_pca_manifold.png")
    page.screenshot(path=shot4)
    print(f"[+] Saved PCA Manifold Proof: {shot4}", flush=True)
    
    # 5. Qiskit Grover Oracle Tab
    print("[*] Testing Qiskit Grover Oracle Tab...", flush=True)
    page.locator('#tab-btn-quantum').click()
    time.sleep(0.8)
    page.locator('button:has-text("Run Qiskit Sim")').click()
    time.sleep(2.0)
    shot5 = str(artifact_dir / "browser_proof_05_quantum_oracle.png")
    page.screenshot(path=shot5)
    print(f"[+] Saved Quantum Oracle Proof: {shot5}", flush=True)
    
    browser.close()
    print("[✓] All live browser screenshots captured successfully!", flush=True)
