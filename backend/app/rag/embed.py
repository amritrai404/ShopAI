from __future__ import annotations

import logging
from functools import lru_cache

import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _get_model():
    """
    Lazily load SentenceTransformer on first use.
    Import is inside the function so the heavy library doesn't load at startup
    (important for Render free tier with 512MB RAM).
    """
    from sentence_transformers import SentenceTransformer

    logger.info("Loading SentenceTransformer model (lazy, CPU-only)...")
    model = SentenceTransformer(settings.embedding_model, device="cpu")
    logger.info("SentenceTransformer model loaded.")
    return model


def get_embedding_dim() -> int:
    return _get_model().get_sentence_embedding_dimension()


def embed_texts(texts: list[str]) -> np.ndarray:
    """Returns float32 array shape (n, dim), L2-normalized for cosine similarity via FAISS."""
    if not texts:
        return np.zeros((0, get_embedding_dim()), dtype=np.float32)

    model = _get_model()
    embeddings = model.encode(
        texts,
        batch_size=8,  # small batch to keep peak memory low
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return embeddings.astype(np.float32)