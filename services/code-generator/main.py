import structlog
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic_settings import BaseSettings, SettingsConfigDict

from generator.engine import CodeGeneratorEngine
from generator.schemas import CodeGenRequest, CodeGenResponse

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    service_name: str = "code-generator"
    environment: str = "development"

settings = Settings()

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()

engine = CodeGeneratorEngine()

app = FastAPI(
    title="AutoAI OS — Code Generator",
    description="Converts ML architecture JSON into working code",
    version="0.1.0",
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
Instrumentator().instrument(app).expose(app)

@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.service_name}

@app.post("/api/v1/codegen/generate", response_model=CodeGenResponse)
async def generate_code(request: CodeGenRequest):
    """
    Takes an ArchitectureOutput JSON and generates a complete working project.
    """
    logger.info("codegen.request", project=request.architecture.get("project_name"))
    try:
        result = engine.generate(request.architecture)
        return result
    except Exception as e:
        logger.error("codegen.error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/codegen/generate-and-save")
async def generate_and_save(request: CodeGenRequest):
    """
    Generates code AND writes files to disk under /tmp/autoai-generated/<project_name>/
    """
    import os
    result = engine.generate(request.architecture)
    project_name = result.project_name
    output_dir = f"/tmp/autoai-generated/{project_name}"
    os.makedirs(output_dir, exist_ok=True)

    written = []
    for f in result.files:
        path = os.path.join(output_dir, f.filename)
        with open(path, "w") as fp:
            fp.write(f.content)
        written.append(path)

    logger.info("codegen.saved", dir=output_dir, files=len(written))
    return {
        "project_name": project_name,
        "output_dir": output_dir,
        "files_written": written,
        "setup_instructions": result.setup_instructions,
        "run_commands": result.run_commands,
    }
