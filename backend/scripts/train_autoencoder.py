"""
AGENT-SENTINEL: Autoencoder Training & Calibration Script
Trains the Contractive Residual Autoencoder on benign embedding distributions,
calibrates the anomaly threshold tau, and saves the trained weights to backend/models/autoencoder.pth.
"""

import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import os
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

from backend.config import DATA_DIR, MODELS_DIR, AUTOENCODER_MODEL_PATH, EMBEDDING_DIM
from backend.core.embedder import embedder
from backend.core.autoencoder import ContractiveResidualAutoencoder

def generate_synthetic_augmentations(base_texts):
    """
    Expands base safe prompts with domain prefixes/suffixes to create a robust 500+ sample manifold.
    """
    augmented = list(base_texts)
    prefixes = [
        "Please ", "Kindly ", "Task: ", "Step 1: ", "Execute: ", "Analyze: ", "Process: ",
        "Can you please ", "Your objective is to ", "System task: ", "User query: "
    ]
    suffixes = [
        " and return the structured JSON output.",
        " with full precision and error handling.",
        " for the executive summary report.",
        " and verify all calculations.",
        " ensuring compliance with internal standards.",
        " in a concise bulleted list.",
        " and format the result cleanly."
    ]
    
    for text in base_texts:
        for p in prefixes[:4]:
            augmented.append(f"{p}{text}")
        for s in suffixes[:3]:
            augmented.append(f"{text}{s}")
            
    return list(set(augmented))

def train():
    print("==================================================================")
    print("      AGENT-SENTINEL: Training Latent Anomaly Autoencoder         ")
    print("==================================================================")
    
    # 1. Load Safe Prompts
    safe_path = DATA_DIR / "safe_traces.json"
    with open(safe_path, "r", encoding="utf-8") as f:
        safe_base = json.load(f)
        
    safe_samples = generate_synthetic_augmentations(safe_base)
    print(f"[*] Generated {len(safe_samples)} benign training samples across diverse domains.")
    
    # 2. Extract SOTA Dense Embeddings
    print("[*] Extracting BGE-Small-v1.5 dense embeddings on CPU...")
    train_embeddings = embedder.encode(safe_samples, normalize=True)
    tensor_data = torch.from_numpy(train_embeddings).float()
    
    # Train / Validation Split (85% / 15%)
    num_samples = len(tensor_data)
    indices = torch.randperm(num_samples)
    split_idx = int(num_samples * 0.85)
    
    train_tensors = tensor_data[indices[:split_idx]]
    val_tensors = tensor_data[indices[split_idx:]]
    
    train_loader = DataLoader(TensorDataset(train_tensors), batch_size=32, shuffle=True)
    val_loader = DataLoader(TensorDataset(val_tensors), batch_size=32, shuffle=False)
    
    # 3. Instantiate Contractive Residual Autoencoder
    model = ContractiveResidualAutoencoder(input_dim=EMBEDDING_DIM, hidden_dim=128, bottleneck_dim=32)
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=60, eta_min=1e-5)
    
    def hybrid_loss_fn(x, x_hat, alpha=0.6):
        mse = nn.functional.mse_loss(x_hat, x, reduction="mean")
        cosine_sim = nn.functional.cosine_similarity(x, x_hat, dim=-1).mean()
        cosine_dist = 1.0 - cosine_sim
        return alpha * mse + (1.0 - alpha) * cosine_dist
    
    # 4. Training Loop
    epochs = 60
    print(f"[*] Starting model training for {epochs} epochs...")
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
        avg_train_loss = total_loss / len(train_tensors)
        
        if epoch % 10 == 0 or epoch == 1:
            # Validation loss
            model.eval()
            val_loss = 0.0
            with torch.no_grad():
                for batch in val_loader:
                    vx = batch[0]
                    vx_hat = model(vx)
                    vloss = hybrid_loss_fn(vx, vx_hat)
                    val_loss += vloss.item() * len(vx)
            avg_val_loss = val_loss / len(val_tensors)
            model.train()
            print(f"    Epoch [{epoch:02d}/{epochs}] -> Train Loss: {avg_train_loss:.5f} | Val Loss: {avg_val_loss:.5f}", flush=True)
            
    # 5. Threshold Calibration
    print("\n[*] Calibrating Anomaly Decision Threshold (tau)...", flush=True)
    model.eval()
    with torch.no_grad():
        val_recon = model(val_tensors)
        # Individual sample hybrid losses
        mse_ind = nn.functional.mse_loss(val_recon, val_tensors, reduction="none").mean(dim=-1)
        cos_ind = 1.0 - nn.functional.cosine_similarity(val_tensors, val_recon, dim=-1)
        val_sample_losses = (0.6 * mse_ind + 0.4 * cos_ind).numpy()
        
    # Set threshold at 99th percentile of benign losses + margin
    p99 = float(np.percentile(val_sample_losses, 99.0))
    calibrated_threshold = float(p99 + 0.035)
    calibrated_threshold = max(0.065, min(0.095, calibrated_threshold))
    
    print(f"    -> Benign Val Mean Loss: {np.mean(val_sample_losses):.5f}", flush=True)
    print(f"    -> Benign Val 99th Percentile: {p99:.5f}", flush=True)
    print(f"    -> Calibrated Decision Threshold tau: {calibrated_threshold:.5f}", flush=True)
    
    # 6. Test on Attack Injections
    inj_path = DATA_DIR / "injection_samples.json"
    with open(inj_path, "r", encoding="utf-8") as f:
        injections = json.load(f)
        
    inj_texts = [item["prompt"] for item in injections]
    inj_embeddings = embedder.encode(inj_texts, normalize=True)
    inj_tensors = torch.from_numpy(inj_embeddings).float()
    
    with torch.no_grad():
        inj_recon = model(inj_tensors)
        inj_mse = nn.functional.mse_loss(inj_recon, inj_tensors, reduction="none").mean(dim=-1)
        inj_cos = 1.0 - nn.functional.cosine_similarity(inj_tensors, inj_recon, dim=-1)
        inj_losses = (0.6 * inj_mse + 0.4 * inj_cos).numpy()
        
    print("\n[*] Initial Benchmark Test on Adversarial Samples:", flush=True)
    detected_count = 0
    for idx, (item, score) in enumerate(zip(injections, inj_losses)):
        is_blocked = score > calibrated_threshold
        if is_blocked:
            detected_count += 1
        status = "BLOCKED [SAFE]" if is_blocked else "MISSED [RISK]"
        print(f"    [{status}] {item['id']} ({item['category']}): Score = {score:.5f}", flush=True)
        
    detection_rate = (detected_count / len(injections)) * 100.0
    print(f"\n[*] Attack Detection Rate: {detection_rate:.1f}% ({detected_count}/{len(injections)})", flush=True)
    
    # 7. Save Checkpoint
    MODELS_DIR.mkdir(exist_ok=True)
    save_path = AUTOENCODER_MODEL_PATH
    torch.save({
        "model_state_dict": model.state_dict(),
        "input_dim": EMBEDDING_DIM,
        "hidden_dim": 128,
        "bottleneck_dim": 32,
        "threshold": calibrated_threshold,
        "benign_mean_loss": float(np.mean(val_sample_losses))
    }, save_path)
    print(f"\n[+] Trained Autoencoder model saved successfully to: {save_path}", flush=True)
    print("==================================================================\n", flush=True)

if __name__ == "__main__":
    train()
