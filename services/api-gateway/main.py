
import os
import time
import structlog
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic_settings import BaseSettings, SettingsConfigDict
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram

structlog.configure(processors=[
    structlog.processors.TimeStamper(fmt="iso"),
    structlog.processors.add_log_level,
    structlog.processors.JSONRenderer(),
])
logger = structlog.get_logger()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    architect_url: str  = "http://localhost:8001"
    codegen_url:   str  = "http://localhost:8002"
    rag_url:       str  = "http://localhost:8003"
    trainer_url:   str  = "http://localhost:8004"


settings = Settings()

# Prometheus custom metrics
REQUEST_COUNT = Counter(
    "autoai_gateway_requests_total",
    "Total requests per service",
    ["service", "endpoint", "status"]
)
PIPELINE_DURATION = Histogram(
    "autoai_pipeline_duration_seconds",
    "End-to-end pipeline duration",
    buckets=[1, 5, 10, 30, 60, 120, 300]
)

app = FastAPI(title="AutoAI OS — API Gateway", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
Instrumentator().instrument(app).expose(app)


def _client(timeout: float = 120.0):
    return httpx.Client(timeout=timeout)


@app.get("/health")
async def health():
    """Health check all downstream services."""
    services = {
        "architect":  settings.architect_url,
        "codegen":    settings.codegen_url,
        "rag":        settings.rag_url,
        "trainer":    settings.trainer_url,
    }
    results = {}
    with _client(timeout=3.0) as client:
        for name, url in services.items():
            try:
                r = client.get(f"{url}/health")
                results[name] = "ok" if r.status_code == 200 else "degraded"
            except Exception:
                results[name] = "down"
    overall = "ok" if all(v == "ok" for v in results.values()) else "degraded"
    return {"status": overall, "services": results}


@app.post("/api/v1/pipeline/run")
async def run_full_pipeline(request: Request):
    """
    Master endpoint — runs the full AutoAI OS pipeline:
    idea → architecture → code → train → register
    """
    body = await request.json()
    idea  = body.get("idea", "")
    scale = body.get("target_scale", "medium")

    if not idea:
        raise HTTPException(status_code=400, detail="'idea' field is required")

    logger.info("pipeline.start", idea=idea[:80])
    start = time.time()

    with _client(timeout=300.0) as client:
        # Step 1: Architect
        try:
            r = client.post(f"{settings.architect_url}/api/v1/architect/design",
                            json={"idea": idea, "target_scale": scale})
            arch = r.json()
            REQUEST_COUNT.labels("architect", "/design", str(r.status_code)).inc()
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Architect failed: {e}")

        # Step 2: Code Generation
        try:
            r = client.post(f"{settings.codegen_url}/api/v1/codegen/generate-and-save",
                            json={"architecture": arch})
            codegen = r.json()
            REQUEST_COUNT.labels("codegen", "/generate-and-save", str(r.status_code)).inc()
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"CodeGen failed: {e}")

        # Step 3: RAG — ingest architecture as knowledge
        try:
            arch_summary = (
                f"Project {arch.get('project_name')} uses {arch.get('tech_stack', [])} "
                f"for {arch.get('problem_type', 'ML')}. "
                f"Models: {arch.get('models', [])}."
            )
            client.post(f"{settings.rag_url}/api/v1/rag/ingest",
                        json={"texts": [arch_summary],
                              "metadata": [{"type": "architecture", "project": arch.get("project_name")}],
                              "collection": "autoai-knowledge"})
            REQUEST_COUNT.labels("rag", "/ingest", "200").inc()
        except Exception:
            pass  # RAG ingest is non-blocking

        # Step 4: Training
        try:
            r = client.post(f"{settings.trainer_url}/api/v1/trainer/run",
                            json={"project_name": arch.get("project_name"),
                                  "project_dir":   codegen.get("output_dir"),
                                  "mlflow_tracking_uri": "http://localhost:5000"},
                            timeout=300.0)
            training = r.json()
            REQUEST_COUNT.labels("trainer", "/run", str(r.status_code)).inc()
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Trainer failed: {e}")

    duration = time.time() - start
    PIPELINE_DURATION.observe(duration)
    logger.info("pipeline.complete", project=arch.get("project_name"),
                duration_s=round(duration, 1), status=training.get("status"))

    return {
        "status": "complete",
        "duration_seconds": round(duration, 1),
        "project_name":  arch.get("project_name"),
        "architecture":  arch,
        "generated_files": codegen.get("files", []),
        "output_dir":    codegen.get("output_dir"),
        "training":      training,
    }


# ── Proxy routes ──────────────────────────────────────────────────────────────

@app.post("/api/v1/architect/{path:path}")
async def proxy_architect(path: str, request: Request):
    body = await request.body()
    with _client() as c:
        r = c.post(f"{settings.architect_url}/api/v1/architect/{path}",
                   content=body, headers={"Content-Type": "application/json"})
    return JSONResponse(r.json(), status_code=r.status_code)


@app.post("/api/v1/codegen/{path:path}")
async def proxy_codegen(path: str, request: Request):
    body = await request.body()
    with _client() as c:
        r = c.post(f"{settings.codegen_url}/api/v1/codegen/{path}",
                   content=body, headers={"Content-Type": "application/json"})
    return JSONResponse(r.json(), status_code=r.status_code)


@app.post("/api/v1/rag/{path:path}")
async def proxy_rag(path: str, request: Request):
    body = await request.body()
    with _client() as c:
        r = c.post(f"{settings.rag_url}/api/v1/rag/{path}",
                   content=body, headers={"Content-Type": "application/json"})
    return JSONResponse(r.json(), status_code=r.status_code)


@app.post("/api/v1/trainer/{path:path}")
async def proxy_trainer(path: str, request: Request):
    body = await request.body()
    with _client(timeout=300.0) as c:
        r = c.post(f"{settings.trainer_url}/api/v1/trainer/{path}",
                   content=body, headers={"Content-Type": "application/json"})
    return JSONResponse(r.json(), status_code=r.status_code)


@app.get("/api/v1/trainer/{path:path}")
async def proxy_trainer_get(path: str):
    with _client() as c:
        r = c.get(f"{settings.trainer_url}/api/v1/trainer/{path}")
    return JSONResponse(r.json(), status_code=r.status_code)
