"""
AGENT-SENTINEL Configuration Settings
Configures local LLM connections, embedding models, anomaly thresholds, and system paths.
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"

# Ensure runtime directories exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# Local Embedding Model (SOTA MTEB Benchmark)
EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIM = 384
DEVICE = "cpu"

# Anomaly Detection Autoencoder Settings
AUTOENCODER_MODEL_PATH = MODELS_DIR / "autoencoder.pth"
ANOMALY_THRESHOLD = 0.050      # Scores above 0.050 trip the circuit breaker
SANITIZED_SAFE_THRESHOLD = 0.038  # Sanitized prompt must be below 0.038 to resume execution

# Local LLM Host (OpenAI-compatible endpoint in WSL on port 8085)
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:8085/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "local-no-key-required")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "qwen")
LLM_TIMEOUT = 30.0  # Seconds

# Server Settings
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 8000
FRONTEND_ORIGIN = "http://localhost:5173"
