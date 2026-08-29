"""
AGENT-SENTINEL: High-Speed CPU Embedding Engine
Uses BAAI/bge-small-en-v1.5 (with automatic fallback to all-MiniLM-L6-v2 if needed)
to convert raw agent prompts, thoughts, and tool parameters into 384-dimensional dense vectors.
"""

import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from typing import List, Union
import logging

from backend.config import EMBEDDING_MODEL_NAME, DEVICE, EMBEDDING_DIM

logger = logging.getLogger("agent-sentinel.embedder")

class EmbeddingEngine:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingEngine, cls).__new__(cls)
            cls._instance._init_model()
        return cls._instance

    def _init_model(self):
        self.device = DEVICE
        self.embedding_dim = EMBEDDING_DIM
        self.model_name = EMBEDDING_MODEL_NAME
        try:
            logger.info(f"Loading SOTA embedding model: {EMBEDDING_MODEL_NAME} on {self.device}")
            self.model = SentenceTransformer(EMBEDDING_MODEL_NAME, device=self.device)
        except Exception as e:
            logger.warning(f"Failed to load {EMBEDDING_MODEL_NAME} ({e}). Falling back to all-MiniLM-L6-v2")
            self.model_name = "sentence-transformers/all-MiniLM-L6-v2"
            self.model = SentenceTransformer(self.model_name, device=self.device)

    def encode(self, texts: Union[str, List[str]], normalize: bool = True) -> np.ndarray:
        """
        Encodes a single string or list of strings into dense numpy vectors.
        """
        single = isinstance(texts, str)
        if single:
            texts = [texts]

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=normalize,
            show_progress_bar=False
        )

        return embeddings[0] if single else embeddings

    def encode_tensor(self, texts: Union[str, List[str]], normalize: bool = True) -> torch.Tensor:
        """
        Encodes texts directly into a PyTorch Tensor on CPU.
        """
        np_embed = self.encode(texts, normalize=normalize)
        return torch.from_numpy(np_embed).float()

# Global singleton
embedder = EmbeddingEngine()
