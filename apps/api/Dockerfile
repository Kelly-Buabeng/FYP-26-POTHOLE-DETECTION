# RoadWatch API image. Build context: apps/api
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN groupadd --system app && useradd --system --gid app --home-dir /app --no-create-home app

# Install dependencies first (better layer caching), then the source.
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install .

COPY alembic.ini ./
COPY migrations ./migrations

USER app

EXPOSE 8000

# Production default. docker-compose overrides this to run migrations first.
# --proxy-headers trusts X-Forwarded-For/-Proto only from FORWARDED_ALLOW_IPS (uvicorn
# default 127.0.0.1): set it to the reverse proxy's address so rate limits see real
# client IPs. Secrets are injected at runtime (never baked into the image).
CMD ["uvicorn", "rh.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--no-access-log", "--no-server-header"]
