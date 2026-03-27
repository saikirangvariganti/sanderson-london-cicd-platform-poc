"""
Sanderson London — CI/CD Platform Demo Application
A minimal Flask application demonstrating health checks, metrics exposure,
and structured logging — patterns used in production-grade Kubernetes deployments.
"""

import os
import time
import logging
import json
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST,
)

# ---------------------------------------------------------------------------
# Logging setup — structured JSON for ELK ingestion
# ---------------------------------------------------------------------------
class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": "sanderson-london-app",
            "environment": os.getenv("APP_ENV", "development"),
        }
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Prometheus metrics
# ---------------------------------------------------------------------------
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
)
APP_INFO = Gauge(
    "app_info",
    "Application metadata",
    ["version", "environment"],
)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_ENV = os.getenv("APP_ENV", "development")
APP_START_TIME = time.time()

# Set app info metric
APP_INFO.labels(version=APP_VERSION, environment=APP_ENV).set(1)

# ---------------------------------------------------------------------------
# Flask application
# ---------------------------------------------------------------------------
app = Flask(__name__)


@app.before_request
def start_timer():
    request.start_time = time.time()


@app.after_request
def record_metrics(response):
    latency = time.time() - getattr(request, "start_time", time.time())
    endpoint = request.endpoint or "unknown"
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status_code=response.status_code,
    ).inc()
    REQUEST_LATENCY.labels(method=request.method, endpoint=endpoint).observe(latency)
    return response


@app.route("/health")
def health():
    """Kubernetes liveness + readiness probe endpoint."""
    uptime_seconds = int(time.time() - APP_START_TIME)
    return jsonify(
        {
            "status": "healthy",
            "version": APP_VERSION,
            "environment": APP_ENV,
            "uptime_seconds": uptime_seconds,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ), 200


@app.route("/ready")
def ready():
    """Kubernetes readiness probe — checks dependencies."""
    return jsonify({"status": "ready"}), 200


@app.route("/metrics")
def metrics():
    """Prometheus metrics endpoint — scraped by Prometheus every 15s."""
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.route("/")
def index():
    """Root endpoint — basic application info."""
    logger.info("Root endpoint accessed", extra={"remote_addr": request.remote_addr})
    return jsonify(
        {
            "application": "Sanderson London CI/CD Platform POC",
            "version": APP_VERSION,
            "environment": APP_ENV,
            "endpoints": ["/health", "/ready", "/metrics", "/info"],
            "github": "https://github.com/saikirangvariganti/sanderson-london-cicd-platform-poc",
        }
    ), 200


@app.route("/info")
def info():
    """Application info endpoint."""
    return jsonify(
        {
            "name": "sanderson-london-app",
            "version": APP_VERSION,
            "description": "CI/CD Platform demonstration for Sanderson London DevOps Engineer role",
            "technologies": [
                "Docker",
                "Kubernetes",
                "Terraform",
                "Ansible",
                "GitHub Actions",
                "Prometheus",
                "Grafana",
                "ELK Stack",
            ],
        }
    ), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    debug = os.getenv("APP_ENV", "production") == "development"
    logger.info(f"Starting Sanderson London App v{APP_VERSION} on port {port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
