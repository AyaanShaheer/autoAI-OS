from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ModelMetrics(BaseModel):
    project_name: str
    roc_auc: float
    f1: float
    precision: float
    recall: float
    recorded_at: datetime = datetime.utcnow()

class DriftReport(BaseModel):
    project_name: str
    drift_detected: bool
    drift_score: float
    recommendation: str

class SelfImprovementAction(BaseModel):
    action_type: str        # retrain | update_prompt | scale_up | alert
    reason: str
    project_name: str
    triggered_at: datetime = datetime.utcnow()
    status: str = "pending"
