# 🤖 AutoAI OS

> An autonomous AI platform that converts an idea into a production-ready ML system — with self-healing infrastructure, agentic MLOps pipelines, and a self-improving feedback loop.

## Architecture
User Idea (text)
│
▼
┌─────────────────┐
│ AI Architect │ ← LLM reasoning (Groq/Gemini)
│ Agent │ Breaks idea → data pipeline + model + infra design
└────────┬────────┘
│
▼
┌─────────────────┐
│ Code Generator │ ← LangChain agents generate FastAPI + Dockerfiles + Helm
└────────┬────────┘
│
▼
┌─────────────────┐
│ Orchestrator │ ← Go service — coordinates all agents via task queue
└────────┬────────┘
├──────────────────────────────┐
▼ ▼
┌─────────────────┐ ┌─────────────────┐
│ Model Trainer │ │ Infra Provision │
│ (MLflow) │ │ (Terraform/K8s) │
└────────┬────────┘ └─────────────────┘
│
▼
┌─────────────────┐
│ RAG Pipeline │ ← Embeddings + Qdrant vector DB
└────────┬────────┘
│
▼
┌─────────────────┐
│ Observability │ ← Prometheus + Grafana + drift detection
└────────┬────────┘
│
▼
┌─────────────────┐
│ Self-Improver │ ← Monitors metrics → retrains → redeploys
└─────────────────┘


## Tech Stack

| Layer | Technology |
|---|---|
| API Gateway | FastAPI + Python |
| Orchestrator | Go |
| AI Agents | LangChain + CrewAI |
| LLMs | Groq (primary) / Gemini (fallback) |
| ML Training | PyTorch + Scikit-learn + MLflow |
| Vector DB | Qdrant |
| Task Queue | Redis + Celery / Kafka |
| Storage | MinIO (S3-compatible) |
| Infra | Terraform + Kubernetes + Helm |
| Monitoring | Prometheus + Grafana + OpenTelemetry |
| Frontend | React + WebSockets |

## Quickstart

```bash
# 1. Clone and setup
git clone <repo>
cd autoai-os
make setup           # copies .env.example → .env

# 2. Add your API keys to .env
nano .env            # fill GROQ_API_KEY and/or GEMINI_API_KEY

# 3. Start all infrastructure
make up

# 4. Verify everything is running
docker compose ps
```

## Phases

- [x] **Phase 1** — Scaffold + Infrastructure
- [ ] **Phase 2** — AI Architect Agent + Code Generator
- [ ] **Phase 3** — MLOps Pipeline Automation
- [ ] **Phase 4** — K8s Deployment + Scaling
- [ ] **Phase 5** — Observability + Self-Improvement

## Services

| Service | Port | Description |
|---|---|---|
| API Gateway | 8000 | Main entry point for all user requests |
| Architect Agent | 8001 | LLM-powered system design reasoning |
| Code Generator | 8002 | Generates FastAPI, Dockerfiles, Helm charts |
| Orchestrator | 8003 | Go-based task coordination engine |
| Model Trainer | 8004 | PyTorch training + MLflow tracking |
| RAG Pipeline | 8005 | Embeddings + vector search |
| MLflow | 5000 | Model registry and experiment tracking |
| MinIO | 9000 | S3-compatible artifact storage |
| Qdrant | 6333 | Vector database |
| Prometheus | 9090 | Metrics collection |
| Grafana | 3001 | Dashboards and alerting |
