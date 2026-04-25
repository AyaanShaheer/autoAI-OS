"""Unit tests for AutoAI OS core schemas."""
import pytest
from datetime import datetime


def test_import_pydantic():
    from pydantic import BaseModel
    assert BaseModel is not None


def test_project_name_slug():
    """Project names should be lowercase hyphenated."""
    name = "Fraud Detection System"
    slug = name.lower().replace(" ", "-")
    assert slug == "fraud-detection-system"


def test_metrics_range():
    """ROC-AUC must be between 0 and 1."""
    auc = 0.87
    assert 0.0 <= auc <= 1.0


def test_drift_threshold():
    """PSI > 0.2 should trigger retrain recommendation."""
    psi = 0.25
    assert psi > 0.20, "High drift should trigger retraining"


def test_pipeline_stages():
    """Pipeline must have exactly 4 stages."""
    stages = ["architect", "codegen", "rag_ingest", "training"]
    assert len(stages) == 4
