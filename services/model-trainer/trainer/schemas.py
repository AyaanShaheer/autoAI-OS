from pydantic import BaseModel
from typing import Optional, Dict, Any
from enum import Enum


class JobStatus(str, Enum):
    PENDING   = "pending"
    RUNNING   = "running"
    SUCCESS   = "success"
    FAILED    = "failed"


class TrainingRequest(BaseModel):
    project_name: str
    project_dir: str                          # path to generated project
    experiment_name: Optional[str] = None     # defaults to project_name
    mlflow_tracking_uri: Optional[str] = "http://localhost:5000"
    extra_env: Optional[Dict[str, str]] = {}  # extra env vars for training


class TrainingJob(BaseModel):
    job_id: str
    project_name: str
    status: JobStatus
    mlflow_run_id: Optional[str] = None
    metrics: Optional[Dict[str, float]] = {}
    model_uri: Optional[str] = None
    error: Optional[str] = None
    started_at: Optional[str] = None
    finished_at: Optional[str] = None


class ModelInfo(BaseModel):
    name: str
    version: str
    stage: str        # Staging | Production | Archived
    run_id: str
    metrics: Dict[str, Any]
    artifact_uri: str
