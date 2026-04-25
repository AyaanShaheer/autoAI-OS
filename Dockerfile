FROM python:3.11-slim

WORKDIR /app

# Install uv for fast dependency install
RUN pip install uv

# Copy dependency file first (layer cache)
COPY pyproject.toml .

# Install dependencies
RUN uv pip install --system --no-cache -e ".[dev]"

# Copy source
COPY . .

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001", "--reload"]
