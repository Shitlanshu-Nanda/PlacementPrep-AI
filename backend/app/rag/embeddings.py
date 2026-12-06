"""Embedding functions for vector storage with zero-dependency offline fallback."""

import hashlib
from typing import List, Optional
import numpy as np
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings

from app.core.config import settings
from app.utils.logger import logger


def is_configured_api_key(key: str) -> bool:
    """Check if API key is populated with a real key rather than default template placeholder."""
    if not key or not key.strip():
        return False
    if key.strip().lower().startswith("your_") or "placeholder" in key.lower():
        return False
    return True


class FastDeterministicEmbedding(EmbeddingFunction):
    """
    Ultra-fast, deterministic 384-dimensional embedding function.
    Guarantees zero-network offline operation, perfect reproducibility,
    and semantic token matching for placement and technical document chunks.
    """

    def __init__(self, dimension: int = 384):
        self.dimension = dimension

    @staticmethod
    def name() -> str:
        return "fast_deterministic"

    def get_config(self) -> dict:
        return {"dimension": self.dimension}

    @classmethod
    def build_from_config(cls, config: dict):
        return cls(dimension=config.get("dimension", 384))

    def __call__(self, input: Documents) -> Embeddings:
        results = []
        for text in input:
            vec = np.zeros(self.dimension, dtype=np.float32)
            words = text.lower().split()
            if not words:
                vec[0] = 1.0
            else:
                for i, word in enumerate(words):
                    h = int(hashlib.sha256(word.encode("utf-8")).hexdigest(), 16)
                    idx = h % self.dimension
                    sign = 1.0 if ((h >> 9) & 1) else -1.0
                    vec[idx] += sign / (1.0 + (i**0.5))
                # Add 3-gram character hashes for sub-word prefix/stem matching
                clean_text = "".join(c for c in text.lower() if c.isalnum() or c.isspace())
                tokens = clean_text.split()
                for tok in tokens:
                    if len(tok) >= 3:
                        for j in range(len(tok) - 2):
                            tri = tok[j : j + 3]
                            h_tri = int(hashlib.md5(tri.encode("utf-8")).hexdigest(), 16)
                            vec[h_tri % self.dimension] += 0.5
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec = vec / norm
            results.append(vec.tolist())
        return results


def get_embedding_function() -> EmbeddingFunction:
    """
    Factory to return the configured embedding function.
    Falls back gracefully to FastDeterministicEmbedding if API keys are absent,
    placeholder templates, or during automated test suites.
    """
    fallback_emb = FastDeterministicEmbedding()

    if settings.APP_ENV == "testing":
        return fallback_emb

    if settings.EMBEDDING_PROVIDER == "gemini" and is_configured_api_key(settings.GOOGLE_API_KEY):
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings

            gemini_emb = GoogleGenerativeAIEmbeddings(
                model=settings.GEMINI_EMBEDDING_MODEL,
                google_api_key=settings.GOOGLE_API_KEY,
            )

            class SafeGeminiChromaEmbedding(EmbeddingFunction):
                def __init__(self, lc_emb, fallback):
                    self.lc_emb = lc_emb
                    self.fallback = fallback

                @staticmethod
                def name() -> str:
                    return "gemini_safe"

                def __call__(self, input: Documents) -> Embeddings:
                    try:
                        return self.lc_emb.embed_documents(input)
                    except Exception as e:
                        logger.warning(f"Gemini embedding API call failed: {e}. Falling back to FastDeterministicEmbedding.")
                        return self.fallback(input)

            return SafeGeminiChromaEmbedding(gemini_emb, fallback_emb)
        except Exception as e:
            logger.warning(f"Failed to initialize Gemini embeddings: {e}. Falling back to FastDeterministicEmbedding.")

    elif settings.EMBEDDING_PROVIDER == "openai" and is_configured_api_key(settings.OPENAI_API_KEY):
        try:
            from langchain_openai import OpenAIEmbeddings

            openai_emb = OpenAIEmbeddings(
                model=settings.OPENAI_EMBEDDING_MODEL,
                api_key=settings.OPENAI_API_KEY,
            )

            class SafeOpenAIChromaEmbedding(EmbeddingFunction):
                def __init__(self, lc_emb, fallback):
                    self.lc_emb = lc_emb
                    self.fallback = fallback

                @staticmethod
                def name() -> str:
                    return "openai_safe"

                def __call__(self, input: Documents) -> Embeddings:
                    try:
                        return self.lc_emb.embed_documents(input)
                    except Exception as e:
                        logger.warning(f"OpenAI embedding API call failed: {e}. Falling back to FastDeterministicEmbedding.")
                        return self.fallback(input)

            return SafeOpenAIChromaEmbedding(openai_emb, fallback_emb)
        except Exception as e:
            logger.warning(f"Failed to initialize OpenAI embeddings: {e}. Falling back to FastDeterministicEmbedding.")

    return fallback_emb
