import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch, MagicMock
from main import app
from agent.schemas import ArchitectureOutput


MOCK_ARCHITECTURE = {
    "project_name": "fraud-detection-fintech",
    "problem_statement": "Detect fraudulent transactions in real-time for a fintech platform.",
    "domain": "fintech",
    "complexity": "high",
    "data_sources": [
        {"name": "transactions_db", "type": "postgresql",
         "description": "Raw transaction records", "schema_hint": "id, amount, user_id, timestamp"}
    ],
    "data_pipeline": {
        "ingestion": "Kafka streaming from transaction service",
        "preprocessing": ["null handling", "outlier removal"],
        "feature_engineering": ["velocity features", "time-of-day encoding"],
        "storage": "PostgreSQL + Redis cache",
        "streaming": True,
    },
    "models": [
        {
            "name": "Fraud Classifier",
            "type": "classification",
            "algorithm": "XGBoost",
            "framework": "scikit-learn",
            "rationale": "Handles tabular data well with high AUC on imbalanced datasets",
            "input_features": ["amount", "velocity_1h", "time_of_day"],
            "output": "fraud_probability (float 0-1)",
            "training_data_size": "~500k rows",
        }
    ],
    "api_endpoints": [
        {
            "method": "POST",
            "path": "/api/v1/predict",
            "description": "Score a transaction for fraud",
            "request_schema": {"transaction_id": "str", "amount": "float"},
            "response_schema": {"fraud_probability": "float", "decision": "str"},
        }
    ],
    "infra": {
        "size": "medium",
        "kubernetes": True,
        "gpu_required": False,
        "estimated_cost_usd_month": "$150-300",
        "services": ["FastAPI", "Redis", "PostgreSQL", "Kafka"],
        "storage": ["MinIO", "Qdrant"],
    },
    "tech_stack": ["Python", "FastAPI", "XGBoost", "Kafka", "Redis", "PostgreSQL"],
    "security_considerations": ["API key auth", "PII masking", "rate limiting"],
    "monitoring_metrics": ["latency_p99", "fraud_rate", "model_drift"],
    "estimated_build_time": "3-4 weeks",
    "next_steps": ["Set up data pipeline", "Train baseline model", "Deploy to staging"],
}


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_design_architecture_mocked():
    mock_agent = MagicMock()
    mock_agent.design = AsyncMock(return_value=ArchitectureOutput(**MOCK_ARCHITECTURE))

    import main
    original_agent = main.agent
    main.agent = mock_agent

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/v1/architect/design",
            json={"idea": "Build me a fraud detection system for fintech", "target_scale": "medium"},
        )

    main.agent = original_agent

    assert response.status_code == 200
    data = response.json()
    assert data["project_name"] == "fraud-detection-fintech"
    assert data["domain"] == "fintech"
    assert len(data["models"]) > 0


@pytest.mark.asyncio
async def test_design_idea_too_short():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/v1/architect/design",
            json={"idea": "short"},
        )
    assert response.status_code == 422
