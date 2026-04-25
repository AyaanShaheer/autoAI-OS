from .schemas import GeneratedFile


def generate_dockerfile(arch: dict) -> GeneratedFile:
    content = '''FROM python:3.11-slim

WORKDIR /app

RUN pip install uv

COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

COPY . .

RUN mkdir -p data

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
'''
    return GeneratedFile(filename="Dockerfile", content=content, language="dockerfile")


def generate_docker_compose(arch: dict) -> GeneratedFile:
    project = arch["project_name"]
    services = arch.get("infra", {}).get("services", [])
    storage = arch.get("infra", {}).get("storage", [])

    extra_services = ""

    if "Redis" in services:
        extra_services += '''
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
'''

    if "PostgreSQL" in services:
        extra_services += f'''
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: {project.replace("-", "_")}
      POSTGRES_USER: appuser
      POSTGRES_PASSWORD: apppassword
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U appuser"]
'''

    if "Qdrant" in storage or "MinIO" in storage:
        extra_services += '''
  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage
'''

    content = f'''version: "3.9"

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MLFLOW_TRACKING_URI=http://mlflow:5000
      - MODEL_PATH=/app/model.pkl
    volumes:
      - ./model.pkl:/app/model.pkl:ro
    depends_on:
      - mlflow
    restart: unless-stopped
{extra_services}
  mlflow:
    image: ghcr.io/mlflow/mlflow:v2.11.0
    command: mlflow server --host 0.0.0.0 --port 5000 --default-artifact-root /mlflow/artifacts
    ports:
      - "5000:5000"
    volumes:
      - mlflow_data:/mlflow/artifacts

volumes:
  mlflow_data:
  postgres_data:
  qdrant_data:
'''
    return GeneratedFile(filename="docker-compose.yml", content=content, language="yaml")


def generate_gitignore(_: dict) -> GeneratedFile:
    content = '''__pycache__/
*.py[cod]
.venv/
venv/
*.pkl
*.pt
*.onnx
data/
.env
mlruns/
*.log
dist/
.ruff_cache/
'''
    return GeneratedFile(filename=".gitignore", content=content, language="text")
