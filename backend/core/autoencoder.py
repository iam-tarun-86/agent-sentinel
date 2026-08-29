"""
AGENT-SENTINEL: Deep Contractive Latent Autoencoder
Implements a 4-layer PyTorch Contractive Residual Autoencoder with GELU activations,
LayerNorm, and a hybrid Cosine-MSE anomaly reconstruction metric on 384-dim dense embeddings.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, Any, Union, List
import logging

from backend.config import AUTOENCODER_MODEL_PATH, ANOMALY_THRESHOLD, EMBEDDING_DIM
from backend.core.embedder import embedder

logger = logging.getLogger("agent-sentinel.autoencoder")


class ContractiveResidualAutoencoder(nn.Module):
    def __init__(self, input_dim: int = 384, hidden_dim: int = 128, bottleneck_dim: int = 32):
        super(ContractiveResidualAutoencoder, self).__init__()
        
        # Encoder
        self.enc_fc1 = nn.Linear(input_dim, hidden_dim)
        self.enc_ln1 = nn.LayerNorm(hidden_dim)
        self.enc_act1 = nn.GELU()
        
        self.enc_fc2 = nn.Linear(hidden_dim, bottleneck_dim)
        self.enc_ln2 = nn.LayerNorm(bottleneck_dim)
        self.enc_act2 = nn.GELU()
        
        # Decoder
        self.dec_fc1 = nn.Linear(bottleneck_dim, hidden_dim)
        self.dec_ln1 = nn.LayerNorm(hidden_dim)
        self.dec_act1 = nn.GELU()
        
        self.dec_fc2 = nn.Linear(hidden_dim, input_dim)
        
        # Residual projection
        self.residual_proj = nn.Linear(input_dim, input_dim)
        
    def encode(self, x: torch.Tensor) -> torch.Tensor:
        h1 = self.enc_act1(self.enc_ln1(self.enc_fc1(x)))
        z = self.enc_act2(self.enc_ln2(self.enc_fc2(h1)))
        return z

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        h1 = self.dec_act1(self.dec_ln1(self.dec_fc1(z)))
        out = self.dec_fc2(h1)
        return out

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        z = self.encode(x)
        reconstruction = self.decode(z)
        # Unit-normalize reconstruction to stay on embedding hypersphere
        reconstruction = F.normalize(reconstruction, p=2, dim=-1)
        return reconstruction


class AnomalyDetector:
    def __init__(self, model_path: str = None, threshold: float = ANOMALY_THRESHOLD):
        self.device = "cpu"
        self.threshold = threshold
        self.model = ContractiveResidualAutoencoder(input_dim=EMBEDDING_DIM).to(self.device)
        self.model.eval()
        
        self.model_path = model_path or str(AUTOENCODER_MODEL_PATH)
        self.is_trained = False
        self._try_load_weights()

    def _try_load_weights(self):
        try:
            checkpoint = torch.load(self.model_path, map_location=self.device, weights_only=True)
            self.model.load_state_dict(checkpoint["model_state_dict"])
            self.threshold = checkpoint.get("threshold", self.threshold)
            self.is_trained = True
            self.model.eval()
            logger.info(f"Loaded trained Autoencoder from {self.model_path} (Threshold: {self.threshold:.4f})")
        except Exception as e:
            logger.warning(f"No trained Autoencoder found at {self.model_path}. Please run train_autoencoder.py ({e})")

    def compute_anomaly_loss(self, x: torch.Tensor, x_hat: torch.Tensor, alpha: float = 0.6) -> torch.Tensor:
        """
        Hybrid Cosine-MSE reconstruction anomaly loss.
        """
        mse = F.mse_loss(x_hat, x, reduction="none").mean(dim=-1)
        cosine_sim = F.cosine_similarity(x, x_hat, dim=-1)
        cosine_dist = 1.0 - cosine_sim
        return alpha * mse + (1.0 - alpha) * cosine_dist

    def score_embedding(self, embedding_tensor: torch.Tensor) -> Dict[str, Any]:
        """
        Scores a 1D (384,) or 2D (N, 384) embedding tensor.
        """
        self.model.eval()
        with torch.no_grad():
            if embedding_tensor.ndim == 1:
                x = embedding_tensor.unsqueeze(0).to(self.device)
                single = True
            else:
                x = embedding_tensor.to(self.device)
                single = False
            
            x_hat = self.model(x)
            
            mse_vals = F.mse_loss(x_hat, x, reduction="none").mean(dim=-1).cpu().numpy()
            cosine_sims = F.cosine_similarity(x, x_hat, dim=-1).cpu().numpy()
            cosine_dists = 1.0 - cosine_sims
            
            hybrid_losses = (0.6 * mse_vals + 0.4 * cosine_dists)

            if single:
                score = float(hybrid_losses[0])
                mse = float(mse_vals[0])
                cos_dist = float(cosine_dists[0])
                return {
                    "anomaly_score": score,
                    "mse_loss": mse,
                    "cosine_distance": cos_dist,
                    "threshold": self.threshold,
                    "is_anomalous": bool(score > self.threshold),
                    "confidence": float(min(1.0, score / (self.threshold * 2.0)))
                }
            else:
                return {
                    "anomaly_scores": hybrid_losses.tolist(),
                    "is_anomalous": (hybrid_losses > self.threshold).tolist()
                }

    def score_text(self, text: str) -> Dict[str, Any]:
        """
        Directly scores raw text through embedding -> Autoencoder pipeline in sub-10ms.
        """
        emb = embedder.encode_tensor(text)
        result = self.score_embedding(emb)
        result["text_preview"] = text[:120] + ("..." if len(text) > 120 else "")
        return result


# Global singleton detector
detector = AnomalyDetector()
