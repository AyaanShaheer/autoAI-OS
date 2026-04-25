from pydantic import BaseModel
from typing import List, Optional


class IngestRequest(BaseModel):
    texts: List[str]
    metadata: Optional[List[dict]] = None
    collection: str = "autoai-knowledge"


class SearchRequest(BaseModel):
    query: str
    collection: str = "autoai-knowledge"
    top_k: int = 5


class SearchResult(BaseModel):
    text: str
    score: float
    metadata: dict


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    collection: str
