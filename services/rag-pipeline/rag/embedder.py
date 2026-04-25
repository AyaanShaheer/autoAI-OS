import structlog
from typing import List

logger = structlog.get_logger()

# Lazy-loaded to avoid slow startup
_model = None


def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        logger.info("embedder.loading_model")
        _model = SentenceTransformer("all-MiniLM-L6-v2")  # 80MB, fast, good quality
        logger.info("embedder.model_loaded")
    return _model


def embed(texts: List[str]) -> List[List[float]]:
    model = get_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def embed_single(text: str) -> List[float]:
    return embed([text])[0]
