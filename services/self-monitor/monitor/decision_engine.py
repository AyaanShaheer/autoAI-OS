import structlog
from .schemas import ModelMetrics, DriftReport, SelfImprovementAction

logger = structlog.get_logger()

# Thresholds — tune these for your domain
THRESHOLDS = {
    "roc_auc_min":     0.65,   # retrain if AUC drops below
    "f1_min":          0.50,   # retrain if F1 drops below
    "drift_score_max": 0.30,   # retrain if drift exceeds
}


def evaluate(metrics: ModelMetrics, drift: DriftReport) -> list[SelfImprovementAction]:
    """
    Core decision logic — rule-based + extensible with LLM reasoning.
    Returns list of actions to take.
    """
    actions = []

    # Rule 1: Model performance degraded
    if metrics.roc_auc < THRESHOLDS["roc_auc_min"]:
        actions.append(SelfImprovementAction(
            action_type="retrain",
            reason=f"ROC-AUC {metrics.roc_auc:.3f} below threshold {THRESHOLDS['roc_auc_min']}",
            project_name=metrics.project_name,
        ))
        logger.warning("decision.retrain_triggered",
                       project=metrics.project_name, roc_auc=metrics.roc_auc)

    # Rule 2: F1 poor (class imbalance likely)
    if metrics.f1 < THRESHOLDS["f1_min"] and metrics.roc_auc >= THRESHOLDS["roc_auc_min"]:
        actions.append(SelfImprovementAction(
            action_type="update_prompt",
            reason=f"F1 {metrics.f1:.3f} low — adjusting class weights prompt",
            project_name=metrics.project_name,
        ))

    # Rule 3: Data drift detected
    if drift.drift_detected and drift.drift_score > THRESHOLDS["drift_score_max"]:
        actions.append(SelfImprovementAction(
            action_type="retrain",
            reason=f"Drift score {drift.drift_score:.3f} — distribution shift detected",
            project_name=metrics.project_name,
        ))
        logger.warning("decision.drift_retrain",
                       project=metrics.project_name, drift=drift.drift_score)

    # Rule 4: Everything healthy
    if not actions:
        logger.info("decision.no_action_needed",
                    project=metrics.project_name, roc_auc=metrics.roc_auc)

    return actions