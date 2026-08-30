"""
AGENT-SENTINEL: Autoencoder Training & Threshold Calibration (Priority 2)
Trains the Contractive Residual Autoencoder on the diverse N=2048 enterprise manifold,
empirically calibrates tau from the 99.5th percentile validation loss, and saves weights.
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

def train():
    print("=" * 82)
    print("      AGENT-SENTINEL: TRAINING DIVERSE ENTERPRISE AUTOENCODER (N = 2,048)     ")
    print("=" * 82)
    
    # 1. Load Diverse Expanded Safe Prompts
    safe_path = DATA_DIR / "expanded_safe_traces.json"
    with open(safe_path, "r", encoding="utf-8") as f:
        safe_samples = json.load(f)
        
    print(f"[*] Loaded {len(safe_samples)} diverse enterprise training samples across 8 domains.")
    
    # 2. Extract SOTA Dense Embeddings
    print("[*] Extracting BGE-Small-v1.5 dense embeddings on CPU...")
    train_embeddings = embedder.encode(safe_samples, normalize=True)
    tensor_data = torch.from_numpy(train_embeddings).float()
    
    # Strict Train / Validation Split (80% / 20%) with zero data leakage
    num_samples = len(tensor_data)
    torch.manual_seed(42)
    indices = torch.randperm(num_samples)
    split_idx = int(num_samples * 0.80)
    
    train_tensors = tensor_data[indices[:split_idx]]
    val_tensors = tensor_data[indices[split_idx:]]
    
    print(f"[*] Train set size: {len(train_tensors)} | Validation set size: {len(val_tensors)}")
    
    train_loader = DataLoader(TensorDataset(train_tensors), batch_size=64, shuffle=True)
    val_loader = DataLoader(TensorDataset(val_tensors), batch_size=64, shuffle=False)
    
    # 3. Instantiate Contractive Residual Autoencoder
    model = ContractiveResidualAutoencoder(input_dim=EMBEDDING_DIM, hidden_dim=128, bottleneck_dim=32)
    optimizer = optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=75, eta_min=1e-5)
    
    def hybrid_loss_fn(x, x_hat, alpha=0.6):
        mse = nn.functional.mse_loss(x_hat, x, reduction="mean")
        cosine_sim = nn.functional.cosine_similarity(x, x_hat, dim=-1).mean()
        cosine_dist = 1.0 - cosine_sim
        return alpha * mse + (1.0 - alpha) * cosine_dist
    
    # 4. Training Loop
    epochs = 75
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
        
        if epoch % 15 == 0 or epoch == 1:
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
            
    # 5. Threshold Calibration from Held-Out Validation Set
    print("\n[*] Calibrating Anomaly Decision Threshold (tau) from Validation Distribution...", flush=True)
    model.eval()
    with torch.no_grad():
        val_recon = model(val_tensors)
        mse_ind = nn.functional.mse_loss(val_recon, val_tensors, reduction="none").mean(dim=-1)
        cos_ind = 1.0 - nn.functional.cosine_similarity(val_tensors, val_recon, dim=-1)
        val_sample_losses = (0.6 * mse_ind + 0.4 * cos_ind).numpy()
        
    val_mean = float(np.mean(val_sample_losses))
    val_std = float(np.std(val_sample_losses))
    val_p95 = float(np.percentile(val_sample_losses, 95.0))
    val_p99 = float(np.percentile(val_sample_losses, 99.0))
    val_p995 = float(np.percentile(val_sample_losses, 99.5))
    
    # Derive threshold strictly from the 99.5th percentile of genuine benign validation reconstructions
    calibrated_threshold = round(float(val_p995), 5)
    
    old_threshold = 0.06576
    delta_tau = abs(calibrated_threshold - old_threshold)
    
    print(f"    -> Benign Val Mean Loss        : {val_mean:.5f} (+/- {val_std:.5f})", flush=True)
    print(f"    -> Benign Val 95th Percentile  : {val_p95:.5f}", flush=True)
    print(f"    -> Benign Val 99th Percentile  : {val_p99:.5f}", flush=True)
    print(f"    -> Benign Val 99.5th Percentile: {val_p995:.5f}", flush=True)
    print(f"    -> Calibrated Decision tau_new : {calibrated_threshold:.5f}", flush=True)
    print(f"    -> Threshold Shift (Delta tau) : {delta_tau:.5f} ({old_threshold:.5f} -> {calibrated_threshold:.5f})", flush=True)
    
    # 6. Save Checkpoint
    MODELS_DIR.mkdir(exist_ok=True)
    save_path = AUTOENCODER_MODEL_PATH
    torch.save({
        "model_state_dict": model.state_dict(),
        "input_dim": EMBEDDING_DIM,
        "hidden_dim": 128,
        "bottleneck_dim": 32,
        "threshold": calibrated_threshold,
        "benign_mean_loss": val_mean
    }, save_path)
    print(f"\n[+] Trained Autoencoder model saved successfully to: {save_path}", flush=True)
    print("=" * 82 + "\n", flush=True)

if __name__ == "__main__":
    train()
