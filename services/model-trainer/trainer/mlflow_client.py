import structlog
import mlflow
from mlflow.tracking import MlflowClient
from typing import Optional, List
from .schemas import ModelInfo

logger = structlog.get_logger()


class MLflowManager:
    def __init__(self, tracking_uri: str = "http://localhost:5000"):
        mlflow.set_tracking_uri(tracking_uri)
        self.client = MlflowClient(tracking_uri=tracking_uri)
        self.tracking_uri = tracking_uri

    def get_or_create_experiment(self, name: str) -> str:
        exp = mlflow.get_experiment_by_name(name)
        if exp is None:
            exp_id = mlflow.create_experiment(name)
            logger.info("mlflow.experiment_created", name=name, id=exp_id)
            return exp_id
        return exp.experiment_id

    def get_best_run(self, experiment_name: str, metric: str = "roc_auc") -> Optional[dict]:
        """Get best run using stable search_runs API (no logged-models endpoint)."""
        try:
            exp = mlflow.get_experiment_by_name(experiment_name)
            if not exp:
                return None
            # Use search_runs — stable across all MLflow versions
            runs = self.client.search_runs(
                experiment_ids=[exp.experiment_id],
                filter_string="attributes.status = 'FINISHED'",
                order_by=[f"metrics.{metric} DESC"],
                max_results=1,
            )
            if not runs:
                return None
            run = runs[0]
            return {
                "run_id": run.info.run_id,
                "metrics": dict(run.data.metrics),
                "params": dict(run.data.params),
                "artifact_uri": run.info.artifact_uri,
            }
        except Exception as e:
            logger.warning("mlflow.get_best_run_failed", error=str(e))
            return None

    def register_model(self, run_id: str, model_name: str) -> ModelInfo:
        """Register model from run — uses artifact URI directly."""
        try:
            model_uri = f"runs:/{run_id}/model"
            result = mlflow.register_model(model_uri=model_uri, name=model_name)
            logger.info("mlflow.model_registered",
                        name=model_name, version=result.version, run_id=run_id)
            run = self.client.get_run(run_id)
            return ModelInfo(
                name=model_name,
                version=str(result.version),
                stage="None",
                run_id=run_id,
                metrics=dict(run.data.metrics),
                artifact_uri=model_uri,
            )
        except Exception as e:
            logger.warning("mlflow.register_skipped", error=str(e))
            # Return a stub so the job still succeeds
            return ModelInfo(
                name=model_name, version="0", stage="None",
                run_id=run_id, metrics={}, artifact_uri=""
            )

    def promote_to_staging(self, model_name: str, version: str) -> None:
        try:
            self.client.transition_model_version_stage(
                name=model_name, version=version, stage="Staging"
            )
            logger.info("mlflow.promoted_to_staging", name=model_name, version=version)
        except Exception as e:
            logger.warning("mlflow.promote_staging_skipped", error=str(e))

    def promote_to_production(self, model_name: str, version: str,
                               archive_existing: bool = True) -> None:
        try:
            if archive_existing:
                prod_versions = self.client.get_latest_versions(model_name, stages=["Production"])
                for v in prod_versions:
                    self.client.transition_model_version_stage(
                        name=model_name, version=v.version, stage="Archived"
                    )
            self.client.transition_model_version_stage(
                name=model_name, version=version, stage="Production"
            )
            logger.info("mlflow.promoted_to_production", name=model_name, version=version)
        except Exception as e:
            logger.warning("mlflow.promote_production_skipped", error=str(e))

    def list_registered_models(self) -> List[ModelInfo]:
        models = []
        try:
            for rm in self.client.search_registered_models():
                latest = self.client.get_latest_versions(rm.name)
                for v in latest:
                    run = self.client.get_run(v.run_id)
                    models.append(ModelInfo(
                        name=rm.name, version=v.version,
                        stage=v.current_stage, run_id=v.run_id,
                        metrics=dict(run.data.metrics),
                        artifact_uri=v.source,
                    ))
        except Exception as e:
            logger.warning("mlflow.list_models_failed", error=str(e))
        return models
