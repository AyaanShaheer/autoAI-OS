import httpx
import structlog
from .schemas import SelfImprovementAction

logger = structlog.get_logger()

TRAINER_URL   = "http://model-trainer:8004"
ARCHITECT_URL = "http://architect-agent:8001"


async def execute_action(action: SelfImprovementAction) -> dict:
    """Execute the self-improvement action decided by the engine."""
    logger.info("feedback.executing", action=action.action_type,
                project=action.project_name, reason=action.reason)

    async with httpx.AsyncClient(timeout=300.0) as client:

        if action.action_type == "retrain":
            # Trigger retraining via model-trainer
            r = await client.post(f"{TRAINER_URL}/api/v1/trainer/run",
                json={
                    "project_name": action.project_name,
                    "project_dir": f"/tmp/autoai-generated/{action.project_name}",
                    "mlflow_tracking_uri": "http://mlflow:5000",
                    "reason": action.reason,
                })
            result = r.json()
            logger.info("feedback.retrain_complete",
                        project=action.project_name, status=result.get("status"))
            return {"action": "retrain", "result": result}

        elif action.action_type == "update_prompt":
            # Re-run architecture with improved hint
            r = await client.post(f"{ARCHITECT_URL}/api/v1/architect/design",
                json={
                    "idea": f"Improve {action.project_name}: {action.reason}",
                    "target_scale": "medium",
                })
            result = r.json()
            logger.info("feedback.prompt_updated", project=action.project_name)
            return {"action": "update_prompt", "result": result}

        elif action.action_type == "alert":
            logger.warning("feedback.alert", project=action.project_name,
                           reason=action.reason)
            return {"action": "alert", "message": action.reason}

    return {"action": action.action_type, "status": "no_handler"}
