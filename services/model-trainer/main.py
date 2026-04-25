import structlog
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings, SettingsConfigDict
from prometheus_fastapi_instrumentator import Instrumentator
from trainer.job_runner import JobRunner
from trainer.schemas import TrainingRequest, TrainingJob
from trainer.mlflow_client import MLflowManager

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    service_name: str = "model-trainer"
    mlflow_tracking_uri: str = "http://localhost:5000"
    environment: str = "development"

settings = Settings()

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()

runner = JobRunner(mlflow_uri=settings.mlflow_tracking_uri)
mlflow_mgr = MLflowManager(tracking_uri=settings.mlflow_tracking_uri)

app = FastAPI(
    title="AutoAI OS — Model Trainer",
    description="Triggers training jobs and manages model registry",
    version="0.1.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
Instrumentator().instrument(app).expose(app)


@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.service_name,
            "mlflow": settings.mlflow_tracking_uri}


@app.post("/api/v1/trainer/run", response_model=TrainingJob)
async def run_training(request: TrainingRequest):
    """
    Trigger a training job for a generated project.
    Runs train.py, logs to MLflow, registers the model.
    """
    logger.info("trainer.request", project=request.project_name)
    try:
        job = runner.submit(
            project_name=request.project_name,
            project_dir=request.project_dir,
            experiment_name=request.experiment_name,
            extra_env=request.extra_env or {},
        )
        return job
    except Exception as e:
        logger.error("trainer.error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/trainer/jobs")
async def list_jobs():
    return {"jobs": runner.list_jobs()}


@app.get("/api/v1/trainer/jobs/{job_id}", response_model=TrainingJob)
async def get_job(job_id: str):
    try:
        return runner.get_job(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")


@app.get("/api/v1/trainer/models")
async def list_models():
    """List all registered models from MLflow registry."""
    try:
        models = mlflow_mgr.list_registered_models()
        return {"models": models}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"MLflow unavailable: {e}")


@app.post("/api/v1/trainer/promote/{model_name}/{version}")
async def promote_model(model_name: str, version: str, stage: str = "Production"):
    """Promote a model version to Staging or Production."""
    try:
        if stage == "Production":
            mlflow_mgr.promote_to_production(model_name, version)
        else:
            mlflow_mgr.promote_to_staging(model_name, version)
        return {"status": "ok", "model": model_name, "version": version, "stage": stage}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
