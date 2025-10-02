from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List
from loguru import logger

from config import settings


class EmbeddingGenerator:
    """Generate embeddings for text using sentence-transformers"""

    def __init__(self):
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.target_dim = 1536  # PostgreSQL vector column dimension

    def generate(self, text: str) -> List[float]:
        """Generate embedding vector for text"""
        try:
            # Generate embedding
            embedding = self.model.encode(text, convert_to_numpy=True)

            # Pad or truncate to target dimension
            if len(embedding) < self.target_dim:
                # Pad with zeros
                padding = np.zeros(self.target_dim - len(embedding))
                embedding = np.concatenate([embedding, padding])
            elif len(embedding) > self.target_dim:
                # Truncate
                embedding = embedding[: self.target_dim]

            return embedding.tolist()

        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            # Return zero vector as fallback
            return [0.0] * self.target_dim

    def generate_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)

            # Pad/truncate each embedding
            result = []
            for emb in embeddings:
                if len(emb) < self.target_dim:
                    padding = np.zeros(self.target_dim - len(emb))
                    emb = np.concatenate([emb, padding])
                elif len(emb) > self.target_dim:
                    emb = emb[: self.target_dim]
                result.append(emb.tolist())

            return result

        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            return [[0.0] * self.target_dim for _ in texts]
