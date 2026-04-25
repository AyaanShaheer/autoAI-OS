from pydantic import BaseModel
from typing import List, Dict, Optional

class GeneratedFile(BaseModel):
    filename: str 
    content: str 
    language: str #python | yaml | dockerfile | toml

class CodeGenRequest(BaseModel):
    architecture: dict 
    output_format: Optional[str] = "files" # files | zip

class CodeGenResponse(BaseModel):
    project_name: str 
    files: List[GeneratedFile]
    file_count: int
    setup_instructions: List[str]
    run_commands: List[str]
