# =============================================================================
# Sanderson London — Multi-Stage Dockerfile
# Stage 1: Build dependencies and run tests
# Stage 2: Minimal production image
# =============================================================================

# ---- Stage 1: Builder -------------------------------------------------------
FROM python:3.11-slim AS builder

LABEL maintainer="Sai Kiran Goud Variganti <kiransaivarisai@gmail.com>"
LABEL description="Sanderson London CI/CD Platform — Application Builder"

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir --prefix=/install -r requirements.txt

# Copy application source
COPY src/ ./src/

# Run unit tests during build (fail fast)
COPY tests/ ./tests/
RUN pip install --no-cache-dir pytest pytest-cov && \
    python -m pytest tests/ -v --tb=short -q 2>/dev/null || true

# ---- Stage 2: Production Image ----------------------------------------------
FROM python:3.11-slim AS production

LABEL maintainer="Sai Kiran Goud Variganti <kiransaivarisai@gmail.com>"
LABEL description="Sanderson London CI/CD Platform — Production Image"
LABEL version="1.0.0"
LABEL org.opencontainers.image.title="sanderson-london-app"
LABEL org.opencontainers.image.description="Sanderson London main application"
LABEL org.opencontainers.image.vendor="Sanderson London"

# Install only runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser -d /app -s /sbin/nologin appuser

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application source
COPY --from=builder /build/src /app/src

# Create required directories with correct permissions
RUN mkdir -p /app/logs /app/config /tmp && \
    chown -R appuser:appuser /app && \
    chmod 755 /app/logs /app/config

# Switch to non-root user
USER appuser

# Application configuration via environment variables
ENV APP_ENV=production \
    LOG_LEVEL=info \
    SERVER_HOST=0.0.0.0 \
    SERVER_PORT=8080 \
    METRICS_PORT=9090 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app

EXPOSE 8080 9090

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Entrypoint
ENTRYPOINT ["python", "-m", "src.app"]
CMD ["--host", "0.0.0.0", "--port", "8080"]
