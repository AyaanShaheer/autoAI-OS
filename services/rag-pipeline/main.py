import os
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings, SettingsConfigDict
from prometheus_fastapi_instrumentator import Instrumentator

from rag.schemas import IngestRequest, SearchRequest, SearchResponse
from rag.embedder import embed, embed_single, get_model
from rag.vector_store import VectorStore


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    service_name: str = "rag-pipeline"
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    environment: str = "development"


settings = Settings()
structlog.configure(processors=[
    structlog.processors.TimeStamper(fmt="iso"),
    structlog.processors.add_log_level,
    structlog.processors.JSONRenderer(),
])
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Pre-load embedding model on startup (blocks until downloaded)
    logger.info("startup.loading_embedding_model")
    get_model()
    logger.info("startup.embedding_model_ready")
    yield


app = FastAPI(title="AutoAI OS — RAG Pipeline", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
Instrumentator().instrument(app).expose(app)

store = VectorStore(host=settings.qdrant_host, port=settings.qdrant_port)


@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.service_name}


@app.post("/api/v1/rag/ingest")
async def ingest(request: IngestRequest):
    logger.info("rag.ingest", collection=request.collection, count=len(request.texts))
    try:
        vectors = embed(request.texts)
        count = store.upsert(
            collection=request.collection,
            texts=request.texts,
            vectors=vectors,
            metadata=request.metadata,
        )
        return {"status": "ok", "ingested": count, "collection": request.collection}
    except Exception as e:
        logger.error("rag.ingest_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/rag/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    logger.info("rag.search", query=request.query[:60], collection=request.collection)
    try:
        query_vec = embed_single(request.query)
        results = store.search(
            collection=request.collection,
            query_vector=query_vec,
            top_k=request.top_k,
        )
        return SearchResponse(query=request.query, results=results, collection=request.collection)
    except Exception as e:
        logger.error("rag.search_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/rag/collections/{collection}")
async def collection_info(collection: str):
    return store.collection_info(collection)


@app.post("/api/v1/rag/seed")
async def seed_knowledge():
    docs = [
        {"text": "XGBoost is best for tabular fraud detection with class imbalance. Use scale_pos_weight.", "meta": {"topic": "models", "domain": "fraud"}},
        {"text": "FastAPI with async endpoints handles 10k+ req/s with uvicorn workers.", "meta": {"topic": "backend", "domain": "infra"}},
        {"text": "MLflow tracks experiments, parameters, metrics and model versions.", "meta": {"topic": "mlops", "domain": "tracking"}},
        {"text": "Qdrant is a vector database optimized for cosine similarity search.", "meta": {"topic": "vectordb", "domain": "rag"}},
        {"text": "Kubernetes HPA scales pods based on CPU/memory or custom Prometheus metrics.", "meta": {"topic": "infra", "domain": "k8s"}},
        {"text": "Prometheus scrapes /metrics endpoints every 15s. Grafana visualizes time-series.", "meta": {"topic": "monitoring", "domain": "observability"}},
        {"text": "Fraud detection needs precision-recall tradeoff. F1 score balances both.", "meta": {"topic": "evaluation", "domain": "fraud"}},
        {"text": "Docker multi-stage builds reduce image size by 60-80% for production.", "meta": {"topic": "docker", "domain": "infra"}},
        {"text": "LangChain agents use tools, memory and reasoning loops for autonomous tasks.", "meta": {"topic": "agents", "domain": "ai"}},
        {"text": "Redis pub/sub enables real-time event streaming between microservices.", "meta": {"topic": "messaging", "domain": "infra"}},
    ]
    texts = [d["text"] for d in docs]
    metadata = [d["meta"] for d in docs]
    vectors = embed(texts)
    count = store.upsert("autoai-knowledge", texts, vectors, metadata)
    return {"status": "ok", "seeded": count}
