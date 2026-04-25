import uuid
import structlog
from typing import List, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct
)
from .schemas import SearchResult

logger = structlog.get_logger()

VECTOR_DIM = 384  # all-MiniLM-L6-v2


class VectorStore:
    def __init__(self, host: str = "localhost", port: int = 6333):
        self.client = QdrantClient(host=host, port=port)
        logger.info("vectorstore.connected", host=host, port=port)

    def ensure_collection(self, collection: str) -> None:
        existing = [c.name for c in self.client.get_collections().collections]
        if collection not in existing:
            self.client.create_collection(
                collection_name=collection,
                vectors_config=VectorParams(size=VECTOR_DIM, distance=Distance.COSINE),
            )
            logger.info("vectorstore.collection_created", collection=collection)

    def upsert(self, collection: str, texts: List[str],
               vectors: List[List[float]], metadata: Optional[List[dict]] = None) -> int:
        self.ensure_collection(collection)
        metadata = metadata or [{} for _ in texts]
        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vec,
                payload={"text": txt, **meta},
            )
            for txt, vec, meta in zip(texts, vectors, metadata)
        ]
        self.client.upsert(collection_name=collection, points=points)
        logger.info("vectorstore.upserted", collection=collection, count=len(points))
        return len(points)

    def search(self, collection: str, query_vector: List[float],
               top_k: int = 5) -> List[SearchResult]:
        self.ensure_collection(collection)
        results = []
        try:
            # Try new API first (qdrant-client >= 1.7)
            hits = self.client.query_points(
                collection_name=collection,
                query=query_vector,
                limit=top_k,
                with_payload=True,
            ).points
        except AttributeError:
            # Fallback to legacy API (qdrant-client < 1.7)
            hits = self.client.search(
                collection_name=collection,
                query_vector=query_vector,
                limit=top_k,
                with_payload=True,
            )
        for hit in hits:
            payload = dict(hit.payload)
            text = payload.pop("text", "")
            results.append(SearchResult(text=text, score=hit.score, metadata=payload))
        return results

    def collection_info(self, collection: str) -> dict:
        try:
            info = self.client.get_collection(collection)
            return {
                "name": collection,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
            }
        except Exception:
            return {"name": collection, "vectors_count": 0, "points_count": 0}
