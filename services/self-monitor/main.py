import asyncio
import random
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Gauge

from monitor.schemas import ModelMetrics, DriftReport, SelfImprovementAction
from monitor.decision_engine import evaluate
from monitor.drift_detector import detect_drift
from monitor.feedback_loop import execute_action

structlog.configure(processors=[
    structlog.processors.TimeStamper(fmt="iso"),
    structlog.processors.add_log_level,
    structlog.processors.JSONRenderer(),
])
logger = structlog.get_logger()

# Prometheus metrics
ACTIONS_TOTAL    = Counter("autoai_self_improvement_actions_total",
                            "Self-improvement actions triggered", ["action_type"])
DRIFT_SCORE      = Gauge("autoai_drift_score", "Current PSI drift score", ["project"])
MODEL_AUC        = Gauge("autoai_model_roc_auc", "Latest model ROC-AUC",  ["project"])
MONITOR_CYCLES   = Counter("autoai_monitor_cycles_total", "Total monitor cycles run")

# In-memory state
_action_history: list[dict] = []
_monitor_running = False


async def monitor_loop():
    """
    Background loop — runs every 60s.
    In production: pull real metrics from MLflow + live prediction logs.
    Here: simulates realistic metric drift for demo.
    """
    global _monitor_running
    _monitor_running = True
    cycle = 0
    baseline = [random.gauss(0.5, 0.1) for _ in range(200)]

    while _monitor_running:
        cycle += 1
        await asyncio.sleep(60)
        MONITOR_CYCLES.inc()

        # Simulate gradual drift over time
        drift_factor = min(cycle * 0.02, 0.5)
        current = [random.gauss(0.5 + drift_factor, 0.15) for _ in range(200)]

        # Simulate metric degradation over time
        auc  = max(0.45, 0.85 - cycle * 0.03 + random.uniform(-0.05, 0.05))
        f1   = max(0.00, 0.72 - cycle * 0.04 + random.uniform(-0.05, 0.05))

        metrics = ModelMetrics(
            project_name="fraud-detector",
            roc_auc=round(auc, 3),
            f1=round(f1, 3),
            precision=round(f1 + 0.05, 3),
            recall=round(f1 - 0.05, 3),
        )
        drift = detect_drift("fraud-detector", baseline, current)

        # Update Prometheus gauges
        MODEL_AUC.labels(project="fraud-detector").set(metrics.roc_auc)
        DRIFT_SCORE.labels(project="fraud-detector").set(drift.drift_score)

        # Decide actions
        actions = evaluate(metrics, drift)
        for action in actions:
            ACTIONS_TOTAL.labels(action_type=action.action_type).inc()
            result = await execute_action(action)
            _action_history.append({
                "cycle": cycle,
                "action": action.dict(),
                "result": result,
            })
            if len(_action_history) > 50:
                _action_history.pop(0)

        logger.info("monitor.cycle_complete",
                    cycle=cycle, auc=metrics.roc_auc,
                    drift=drift.drift_score, actions=len(actions))


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(monitor_loop())
    logger.info("monitor.started")
    yield
    _monitor_running = False
    task.cancel()


app = FastAPI(title="AutoAI OS — Self-Monitor", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
Instrumentator().instrument(app).expose(app)


@app.get("/health")
def health():
    return {"status": "ok", "monitor_running": _monitor_running}


@app.get("/api/v1/monitor/status")
def status():
    return {
        "monitor_running": _monitor_running,
        "actions_taken": len(_action_history),
        "recent_actions": _action_history[-5:],
    }


@app.post("/api/v1/monitor/evaluate")
async def manual_evaluate(metrics: ModelMetrics, drift: DriftReport):
    """Manually trigger evaluation with custom metrics."""
    actions = evaluate(metrics, drift)
    results = []
    for action in actions:
        ACTIONS_TOTAL.labels(action_type=action.action_type).inc()
        result = await execute_action(action)
        results.append({"action": action.dict(), "result": result})
    return {"actions_triggered": len(results), "results": results}


@app.get("/api/v1/monitor/history")
def history():
    return {"total": len(_action_history), "actions": _action_history}
