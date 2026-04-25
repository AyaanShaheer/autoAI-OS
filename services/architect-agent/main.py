import structlog
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings, SettingsConfigDict
from prometheus_fastapi_instrumentator import Instrumentator

from agent.architect import ArchitectAgent
from agent.schemas import ArchitectRequest, ArchitectureOutput

# ─── Settings ─────────────────────────────────────────────────────────────────

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM
    groq_api_key: str = ""
    gemini_api_key: str = ""
    llm_primary: str = "groq"
    groq_model: str = "llama-3.3-70b-versatile"
    gemini_model: str = "gemini-1.5-pro"

    # App
    environment: str = "development"
    log_level: str = "INFO"
    service_name: str = "architect-agent"

settings = Settings()

# ─── Logging ──────────────────────────────────────────────────────────────────

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()

# ─── App lifecycle ────────────────────────────────────────────────────────────

agent: ArchitectAgent = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent
    logger.info("startup", service=settings.service_name, env=settings.environment)
    agent = ArchitectAgent(settings)
    yield
    logger.info("shutdown", service=settings.service_name)

# ─── FastAPI ──────────────────────────────────────────────────────────────────

app = FastAPI(
    title="AutoAI OS — Architect Agent",
    description="Converts natural language ideas into complete ML system architectures",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics at /metrics
Instrumentator().instrument(app).expose(app)

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": settings.service_name,
        "llm_primary": settings.llm_primary,
        "llm_configured": bool(settings.groq_api_key or settings.gemini_api_key),
    }

@app.post("/api/v1/architect/design", response_model=ArchitectureOutput)
async def design_architecture(request: ArchitectRequest):
    """
    Given a natural language idea, return a complete ML system architecture.

    Example idea: "Build me a fraud detection system for a fintech startup"
    """
    logger.info("architect.request", idea_length=len(request.idea))
    try:
        result = await agent.design(request)
        logger.info("architect.success", project=result.project_name)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("architect.error", error=str(e))
        raise HTTPException(status_code=500, detail="Architecture generation failed")

@app.get("/api/v1/architect/models")
async def list_available_models():
    """List available LLM models and current routing config."""
    return {
        "primary": {
            "provider": "groq",
            "model": settings.groq_model,
            "configured": bool(settings.groq_api_key),
        },
        "fallback": {
            "provider": "gemini",
            "model": settings.gemini_model,
            "configured": bool(settings.gemini_api_key),
        },
    }