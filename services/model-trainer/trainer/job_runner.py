import os
import uuid
import subprocess
import structlog
from datetime import datetime, timezone
from typing import Dict
from .schemas import TrainingJob, JobStatus
from .mlflow_client import MLflowManager

logger = structlog.get_logger()

# In-memory job store (use Redis in production)
_jobs: Dict[str, TrainingJob] = {}


class JobRunner:
    def __init__(self, mlflow_uri: str = "http://localhost:5000"):
        self.mlflow = MLflowManager(tracking_uri=mlflow_uri)

    def submit(self, project_name: str, project_dir: str,
               experiment_name: str = None, extra_env: dict = None) -> TrainingJob:
        """Submit a training job — runs train.py in the project directory."""
        job_id = str(uuid.uuid4())[:8]
        experiment_name = experiment_name or project_name

        job = TrainingJob(
            job_id=job_id,
            project_name=project_name,
            status=JobStatus.PENDING,
            started_at=datetime.now(timezone.utc).isoformat(),
        )
        _jobs[job_id] = job

        logger.info("job.submitted", job_id=job_id, project=project_name, dir=project_dir)

        # Run training synchronously (use Celery for async in production)
        self._run(job, project_dir, experiment_name, extra_env or {})
        return _jobs[job_id]

    def _run(self, job: TrainingJob, project_dir: str,
             experiment_name: str, extra_env: dict) -> None:
        train_script = os.path.join(project_dir, "train.py")

        if not os.path.exists(train_script):
            job.status = JobStatus.FAILED
            job.error = f"train.py not found at {train_script}"
            logger.error("job.failed", job_id=job.job_id, error=job.error)
            return

        env = {
            **os.environ.copy(),
            "MLFLOW_TRACKING_URI": self.mlflow.tracking_uri,
            "MLFLOW_EXPERIMENT_NAME": experiment_name,
            **extra_env,
        }

        # Install requirements first
        req_file = os.path.join(project_dir, "requirements.txt")
        if os.path.exists(req_file):
            logger.info("job.installing_deps", job_id=job.job_id)
            subprocess.run(
                ["pip", "install", "-r", req_file, "-q"],
                cwd=project_dir, env=env, capture_output=True
            )

        job.status = JobStatus.RUNNING
        logger.info("job.running", job_id=job.job_id)

        try:
            result = subprocess.run(
                ["python3", "train.py"],
                cwd=project_dir,
                env=env,
                capture_output=True,
                text=True,
                timeout=600,  # 10 min max
            )

            if result.returncode != 0:
                job.status = JobStatus.FAILED
                job.error = result.stderr[-2000:] if result.stderr else "Unknown error"
                logger.error("job.failed", job_id=job.job_id, stderr=job.error[:200])
                return

            logger.info("job.train_complete", job_id=job.job_id, stdout=result.stdout[-500:])

            # Fetch best run metrics from MLflow
            best = self.mlflow.get_best_run(experiment_name)
            if best:
                job.mlflow_run_id = best["run_id"]
                job.metrics = best["metrics"]

                # Auto-register and promote to staging
                model_info = self.mlflow.register_model(best["run_id"], job.project_name)
                self.mlflow.promote_to_staging(job.project_name, model_info.version)
                job.model_uri = model_info.artifact_uri

                logger.info("job.model_registered",
                            job_id=job.job_id,
                            model=job.project_name,
                            version=model_info.version,
                            metrics=job.metrics)

            job.status = JobStatus.SUCCESS
            job.finished_at = datetime.now(timezone.utc).isoformat()

        except subprocess.TimeoutExpired:
            job.status = JobStatus.FAILED
            job.error = "Training timed out after 10 minutes"
            logger.error("job.timeout", job_id=job.job_id)
        except Exception as e:
            job.status = JobStatus.FAILED
            job.error = str(e)
            logger.error("job.exception", job_id=job.job_id, error=str(e))

    def get_job(self, job_id: str) -> TrainingJob:
        if job_id not in _jobs:
            raise KeyError(f"Job {job_id} not found")
        return _jobs[job_id]

    def list_jobs(self) -> list:
        return list(_jobs.values())
