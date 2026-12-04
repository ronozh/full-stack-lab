# Development image for the FastAPI backend.
FROM python:3.15.2-slim

# uv = fast Python package manager. Copying its binary from the official image is the
# documented way to install it in Docker.
COPY --from=ghcr.io/astral-sh/uv:0.11.8 /uv /usr/local/bin/uv

# Put the virtualenv OUTSIDE /app: docker-compose bind-mounts ./backend over /app,
# which would otherwise hide a .venv created at build time.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install dependencies first (only re-runs when these two files change -> faster rebuilds).
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

# Then copy the source code. In development the bind mount replaces it anyway.
COPY . .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
