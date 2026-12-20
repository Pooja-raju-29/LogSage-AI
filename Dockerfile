# 1. Base Python image
FROM python:3.13-slim

# 2. Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 3. Set working directory
WORKDIR /app

# 4. Copy project configuration
COPY pyproject.toml uv.lock README.md ./

# 5. Copy application source code
COPY src/ ./src/

# 6. Install project dependencies
RUN uv sync --locked --no-dev

# 7. Copy trained ML artifacts
COPY artifacts/ ./artifacts/

# 8. Activate the virtual environment through PATH
ENV PATH="/app/.venv/bin:$PATH"

# 9. Expose FastAPI port
EXPOSE 8000

# 10. Start FastAPI
CMD ["uvicorn", "logsage_ai.api.main:app", "--host", "0.0.0.0", "--port", "8000"]