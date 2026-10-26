# syntax=docker/dockerfile:1
FROM python:3.12.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.8.0 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN uv venv /opt/venv \
 && VIRTUAL_ENV=/opt/venv uv pip install --no-cache \
      --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match .

FROM python:3.12.12-slim AS runtime
RUN useradd --create-home --uid 10001 app
ENV PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1 SP_ENV=prod
WORKDIR /app
COPY --from=build /opt/venv /opt/venv
COPY alembic.ini ./
COPY migrations ./migrations
USER app
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=30s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"
CMD ["uvicorn", "support_platform.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
