# 🤖 AutoAI OS — Autonomous AI Platform

> A platform that converts a plain-English idea into a production-ready ML system — automatically.

[![CI](https://github.com/YOUR_USERNAME/autoai-os/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/autoai-os/actions)
[![Docker](https://img.shields.io/badge/docker-compose-blue)](docker-compose.yml)
[![Python](https://img.shields.io/badge/python-3.11-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🚀 What It Does

Give AutoAI OS an idea:
```
"Build me a fraud detection system for fintech"
```

It autonomously:
1. 🧠 **Designs the architecture** (LLM agent via Groq)
2. ⚙️ **Generates the code** (FastAPI, Dockerfiles, training scripts)
3. 📦 **Runs MLflow-tracked training** (scikit-learn + XGBoost)
4. 🔍 **Builds a RAG knowledge layer** (Qdrant vector DB)
5. 📊 **Monitors itself** (drift detection + auto-retraining)

## 🧱 Architecture

```
┌─────────────────────────────────────────────────┐
│                  React Dashboard                 │
│                  localhost:3000                  │
└───────────────────┬─────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────┐
│              API Gateway :8000                   │
│         (FastAPI + Prometheus metrics)           │
└──┬──────────┬──────────┬───────────┬────────────┘
   │          │          │           │
┌──▼──┐  ┌───▼──┐  ┌────▼──┐  ┌────▼────┐  ┌──────────┐
│8001 │  │ 8002 │  │ 8003  │  │  8004   │  │  8005    │
│Arch │  │Code  │  │  RAG  │  │Trainer  │  │ Monitor  │
│Agent│  │ Gen  │  │Qdrant │  │ MLflow  │  │Self-Heal │
└─────┘  └──────┘  └───────┘  └─────────┘  └──────────┘
```

## ⚡ Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/autoai-os
cd autoai-os
cp .env.example .env          # Add your GROQ_API_KEY
docker compose up -d          # Launch entire stack
```

Open **http://localhost:3000** → type an idea → click **Run Pipeline**

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| **AI Agents** | LangChain + Groq (LLaMA 3) + Gemini |
| **RAG** | Sentence Transformers + Qdrant |
| **ML** | scikit-learn + XGBoost + MLflow |
| **Backend** | FastAPI + Python 3.11 |
| **Infra** | Docker + docker-compose |
| **Monitoring** | Prometheus + Grafana |
| **Storage** | PostgreSQL + Redis + MinIO |
| **Frontend** | React + Vite |
| **CI/CD** | GitHub Actions |

## 📊 Services

| Service | Port | Description |
|---|---|---|
| Dashboard | 3000 | React UI |
| API Gateway | 8000 | Unified entry point |
| Architect Agent | 8001 | LLM system designer |
| Code Generator | 8002 | Jinja2 code gen |
| RAG Pipeline | 8003 | Vector knowledge base |
| Model Trainer | 8004 | ML training + registry |
| Self-Monitor | 8005 | Drift detection + auto-retrain |
| MLflow | 5000 | Experiment tracking |
| Grafana | 3001 | Metrics dashboards |
| Prometheus | 9090 | Metrics collection |

## 🔁 Self-Improvement Loop

The monitor agent runs every 60s:
1. Pulls latest model metrics from MLflow
2. Computes PSI drift score on prediction distributions  
3. If AUC < 0.65 or PSI > 0.2 → triggers automatic retraining
4. All actions logged to Prometheus → visible in Grafana

## 📁 Project Structure

```
autoai-os/
├── services/
│   ├── architect-agent/    # LLM architecture design
│   ├── code-generator/     # Jinja2 code generation
│   ├── rag-pipeline/       # Embeddings + vector search
│   ├── model-trainer/      # ML training + MLflow
│   ├── api-gateway/        # Unified API + metrics
│   └── self-monitor/       # Drift detection + retraining
├── frontend/               # React dashboard
├── monitoring/             # Prometheus + Grafana configs
├── infra/                  # Docker + MLflow setup
├── tests/                  # Unit tests
├── .github/workflows/      # CI/CD pipelines
└── docker-compose.yml      # Full stack in one command
```

## 🤝 Contributing

PRs welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📄 License

MIT — see [LICENSE](LICENSE).
