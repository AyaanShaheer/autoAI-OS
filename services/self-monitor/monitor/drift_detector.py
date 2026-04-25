import numpy as np
import structlog
from .schemas import DriftReport

logger = structlog.get_logger()


def compute_psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    """
    Population Stability Index — standard industry metric for data drift.
    PSI < 0.1  → stable
    PSI < 0.2  → slight drift
    PSI >= 0.2 → significant drift (retrain)
    """
    expected_pct, _ = np.histogram(expected, bins=bins, density=True)
    actual_pct,   _ = np.histogram(actual,   bins=bins, density=True)

    # Avoid log(0)
    expected_pct = np.where(expected_pct == 0, 1e-6, expected_pct)
    actual_pct   = np.where(actual_pct   == 0, 1e-6, actual_pct)

    psi = np.sum((actual_pct - expected_pct) * np.log(actual_pct / expected_pct))
    return float(abs(psi))


def detect_drift(project_name: str,
                 baseline_scores: list[float],
                 current_scores:  list[float]) -> DriftReport:
    """Compare baseline vs current prediction score distributions."""
    if len(baseline_scores) < 10 or len(current_scores) < 10:
        return DriftReport(
            project_name=project_name,
            drift_detected=False,
            drift_score=0.0,
            recommendation="Insufficient data for drift analysis",
        )

    psi = compute_psi(np.array(baseline_scores), np.array(current_scores))
    drift_detected = psi > 0.10

    recommendation = (
        "No action needed — distribution stable"     if psi < 0.10 else
        "Monitor closely — minor distribution shift" if psi < 0.20 else
        "Retrain recommended — significant drift"
    )

    logger.info("drift.computed", project=project_name, psi=round(psi, 4))
    return DriftReport(
        project_name=project_name,
        drift_detected=drift_detected,
        drift_score=round(psi, 4),
        recommendation=recommendation,
    )