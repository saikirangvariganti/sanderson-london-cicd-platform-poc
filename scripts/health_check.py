#!/usr/bin/env python3
"""
Sanderson London — Infrastructure Health Check Script
Checks the health of all platform components: application nodes,
monitoring stack, Kubernetes pods, and AWS resources.
"""

import argparse
import json
import logging
import os
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from urllib import request, error as urllib_error

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("sanderson-health-check")


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class HealthResult:
    """Result of a single health check."""
    service: str
    status: str          # "healthy" | "degraded" | "unhealthy" | "unknown"
    message: str
    response_time_ms: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")


@dataclass
class HealthReport:
    """Aggregated health report for the entire platform."""
    environment: str
    overall_status: str
    timestamp: str
    checks: List[HealthResult] = field(default_factory=list)
    summary: Dict[str, int] = field(default_factory=dict)

    def add_result(self, result: HealthResult) -> None:
        self.checks.append(result)
        self.summary[result.status] = self.summary.get(result.status, 0) + 1

    def compute_overall_status(self) -> str:
        if self.summary.get("unhealthy", 0) > 0:
            return "unhealthy"
        if self.summary.get("degraded", 0) > 0:
            return "degraded"
        if self.summary.get("healthy", 0) > 0:
            return "healthy"
        return "unknown"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "environment": self.environment,
            "overall_status": self.overall_status,
            "timestamp": self.timestamp,
            "summary": self.summary,
            "checks": [
                {
                    "service": c.service,
                    "status": c.status,
                    "message": c.message,
                    "response_time_ms": round(c.response_time_ms, 2),
                    "details": c.details,
                    "timestamp": c.timestamp,
                }
                for c in self.checks
            ],
        }


# ---------------------------------------------------------------------------
# HTTP helper
# ---------------------------------------------------------------------------

def http_get(url: str, timeout: int = 10) -> Tuple[int, str, float]:
    """
    Perform a GET request and return (status_code, body, elapsed_ms).
    Returns (-1, error_message, elapsed_ms) on connection failure.
    """
    start = time.perf_counter()
    try:
        req = request.Request(url, headers={"User-Agent": "sanderson-health-check/1.0"})
        with request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            elapsed_ms = (time.perf_counter() - start) * 1000
            return resp.status, body, elapsed_ms
    except urllib_error.HTTPError as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return exc.code, str(exc), elapsed_ms
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return -1, str(exc), elapsed_ms


# ---------------------------------------------------------------------------
# Individual check functions
# ---------------------------------------------------------------------------

def check_http_endpoint(
    service: str,
    url: str,
    expected_status: int = 200,
    timeout: int = 10,
) -> HealthResult:
    """Check a generic HTTP endpoint."""
    logger.debug("Checking %s at %s", service, url)
    status_code, body, elapsed_ms = http_get(url, timeout=timeout)

    if status_code == expected_status:
        status = "healthy"
        message = f"HTTP {status_code} — OK ({elapsed_ms:.1f}ms)"
    elif status_code == -1:
        status = "unhealthy"
        message = f"Connection failed: {body}"
    else:
        status = "degraded"
        message = f"Unexpected HTTP {status_code} ({elapsed_ms:.1f}ms)"

    return HealthResult(
        service=service,
        status=status,
        message=message,
        response_time_ms=elapsed_ms,
        details={"url": url, "http_status": status_code},
    )


def check_application_health(base_url: str) -> HealthResult:
    """Check the main application health endpoint."""
    url = f"{base_url}/health"
    status_code, body, elapsed_ms = http_get(url)

    if status_code == 200:
        try:
            data = json.loads(body)
            app_status = data.get("status", "unknown")
            version = data.get("version", "unknown")
            status = "healthy" if app_status in ("ok", "healthy") else "degraded"
            message = f"Application {app_status} — v{version} ({elapsed_ms:.1f}ms)"
            details = {"version": version, "app_status": app_status, "url": url}
        except json.JSONDecodeError:
            status = "healthy"
            message = f"HTTP 200 OK ({elapsed_ms:.1f}ms)"
            details = {"url": url}
    elif status_code == -1:
        status = "unhealthy"
        message = f"Cannot reach application: {body}"
        details = {"url": url, "error": body}
    else:
        status = "unhealthy"
        message = f"Application returned HTTP {status_code}"
        details = {"url": url, "http_status": status_code}

    return HealthResult(
        service="sanderson-app",
        status=status,
        message=message,
        response_time_ms=elapsed_ms,
        details=details,
    )


def check_prometheus_health(prometheus_url: str) -> HealthResult:
    """Check Prometheus is ready and able to scrape targets."""
    # Check readiness
    ready_code, _, elapsed = http_get(f"{prometheus_url}/-/ready")
    if ready_code != 200:
        return HealthResult(
            service="prometheus",
            status="unhealthy",
            message=f"Prometheus not ready (HTTP {ready_code})",
            response_time_ms=elapsed,
            details={"url": prometheus_url},
        )

    # Check target health via API
    targets_code, targets_body, _ = http_get(f"{prometheus_url}/api/v1/targets")
    unhealthy_targets = 0
    total_targets = 0
    if targets_code == 200:
        try:
            targets_data = json.loads(targets_body)
            active = targets_data.get("data", {}).get("activeTargets", [])
            total_targets = len(active)
            unhealthy_targets = sum(1 for t in active if t.get("health") != "up")
        except json.JSONDecodeError:
            pass

    if unhealthy_targets > 0:
        status = "degraded"
        message = f"Prometheus ready — {unhealthy_targets}/{total_targets} targets down ({elapsed:.1f}ms)"
    else:
        status = "healthy"
        message = f"Prometheus ready — {total_targets} targets scraped ({elapsed:.1f}ms)"

    return HealthResult(
        service="prometheus",
        status=status,
        message=message,
        response_time_ms=elapsed,
        details={
            "url": prometheus_url,
            "total_targets": total_targets,
            "unhealthy_targets": unhealthy_targets,
        },
    )


def check_grafana_health(grafana_url: str) -> HealthResult:
    """Check Grafana API health endpoint."""
    url = f"{grafana_url}/api/health"
    status_code, body, elapsed_ms = http_get(url)

    if status_code == 200:
        try:
            data = json.loads(body)
            db_status = data.get("database", "unknown")
            status = "healthy" if db_status == "ok" else "degraded"
            message = f"Grafana healthy — database: {db_status} ({elapsed_ms:.1f}ms)"
            details = {"url": url, "database": db_status, "version": data.get("version", "unknown")}
        except json.JSONDecodeError:
            status = "healthy"
            message = f"Grafana HTTP 200 ({elapsed_ms:.1f}ms)"
            details = {"url": url}
    elif status_code == -1:
        status = "unhealthy"
        message = f"Grafana unreachable: {body}"
        details = {"url": url, "error": body}
    else:
        status = "degraded"
        message = f"Grafana HTTP {status_code} ({elapsed_ms:.1f}ms)"
        details = {"url": url, "http_status": status_code}

    return HealthResult(
        service="grafana",
        status=status,
        message=message,
        response_time_ms=elapsed_ms,
        details=details,
    )


def check_elasticsearch_health(es_url: str) -> HealthResult:
    """Check Elasticsearch cluster health."""
    url = f"{es_url}/_cluster/health"
    status_code, body, elapsed_ms = http_get(url)

    if status_code == 200:
        try:
            data = json.loads(body)
            cluster_status = data.get("status", "unknown")
            # Elasticsearch health: green=healthy, yellow=degraded, red=unhealthy
            status_map = {"green": "healthy", "yellow": "degraded", "red": "unhealthy"}
            status = status_map.get(cluster_status, "unknown")
            unassigned = data.get("unassigned_shards", 0)
            message = (
                f"Elasticsearch cluster {cluster_status} — "
                f"{unassigned} unassigned shards ({elapsed_ms:.1f}ms)"
            )
            details = {
                "url": url,
                "cluster_name": data.get("cluster_name"),
                "cluster_status": cluster_status,
                "number_of_nodes": data.get("number_of_nodes"),
                "unassigned_shards": unassigned,
            }
        except json.JSONDecodeError:
            status = "healthy"
            message = f"Elasticsearch HTTP 200 ({elapsed_ms:.1f}ms)"
            details = {"url": url}
    elif status_code == -1:
        status = "unhealthy"
        message = f"Elasticsearch unreachable: {body}"
        details = {"url": url, "error": body}
    else:
        status = "degraded"
        message = f"Elasticsearch HTTP {status_code} ({elapsed_ms:.1f}ms)"
        details = {"url": url, "http_status": status_code}

    return HealthResult(
        service="elasticsearch",
        status=status,
        message=message,
        response_time_ms=elapsed_ms,
        details=details,
    )


def check_alertmanager_health(alertmanager_url: str) -> HealthResult:
    """Check Alertmanager health."""
    return check_http_endpoint(
        service="alertmanager",
        url=f"{alertmanager_url}/-/healthy",
        expected_status=200,
    )


def check_terraform_state(
    state_bucket: str, environment: str, region: str = "eu-west-2"
) -> HealthResult:
    """Check Terraform state file exists in S3 (uses boto3 if available)."""
    try:
        import boto3  # type: ignore
        s3 = boto3.client("s3", region_name=region)
        key = f"environments/{environment}/terraform.tfstate"
        start = time.perf_counter()
        s3.head_object(Bucket=state_bucket, Key=key)
        elapsed_ms = (time.perf_counter() - start) * 1000
        return HealthResult(
            service="terraform-state",
            status="healthy",
            message=f"Terraform state found: s3://{state_bucket}/{key} ({elapsed_ms:.1f}ms)",
            response_time_ms=elapsed_ms,
            details={"bucket": state_bucket, "key": key, "environment": environment},
        )
    except ImportError:
        return HealthResult(
            service="terraform-state",
            status="unknown",
            message="boto3 not installed — skipping Terraform state check",
            details={"note": "Install boto3 to enable this check"},
        )
    except Exception as exc:
        return HealthResult(
            service="terraform-state",
            status="unhealthy",
            message=f"Cannot access Terraform state: {exc}",
            details={"bucket": state_bucket, "environment": environment, "error": str(exc)},
        )


# ---------------------------------------------------------------------------
# Environment profiles
# ---------------------------------------------------------------------------

ENVIRONMENT_CONFIGS: Dict[str, Dict[str, str]] = {
    "dev": {
        "app_url": os.getenv("APP_URL_DEV", "http://localhost:8080"),
        "prometheus_url": os.getenv("PROMETHEUS_URL", "http://localhost:9090"),
        "grafana_url": os.getenv("GRAFANA_URL", "http://localhost:3000"),
        "elasticsearch_url": os.getenv("ELASTICSEARCH_URL", "http://localhost:9200"),
        "alertmanager_url": os.getenv("ALERTMANAGER_URL", "http://localhost:9093"),
        "terraform_bucket": "sanderson-london-terraform-state",
        "aws_region": "eu-west-2",
    },
    "staging": {
        "app_url": os.getenv("APP_URL_STAGING", "https://app.staging.sanderson-london.internal"),
        "prometheus_url": os.getenv("PROMETHEUS_URL_STAGING", "http://prometheus.staging.internal:9090"),
        "grafana_url": os.getenv("GRAFANA_URL_STAGING", "http://grafana.staging.internal:3000"),
        "elasticsearch_url": os.getenv("ES_URL_STAGING", "http://elasticsearch.staging.internal:9200"),
        "alertmanager_url": os.getenv("AM_URL_STAGING", "http://alertmanager.staging.internal:9093"),
        "terraform_bucket": "sanderson-london-terraform-state",
        "aws_region": "eu-west-2",
    },
    "prod": {
        "app_url": os.getenv("APP_URL_PROD", "https://app.sanderson-london.internal"),
        "prometheus_url": os.getenv("PROMETHEUS_URL_PROD", "http://prometheus.prod.internal:9090"),
        "grafana_url": os.getenv("GRAFANA_URL_PROD", "http://grafana.prod.internal:3000"),
        "elasticsearch_url": os.getenv("ES_URL_PROD", "http://elasticsearch.prod.internal:9200"),
        "alertmanager_url": os.getenv("AM_URL_PROD", "http://alertmanager.prod.internal:9093"),
        "terraform_bucket": "sanderson-london-terraform-state",
        "aws_region": "eu-west-2",
    },
}


# ---------------------------------------------------------------------------
# Main check runner
# ---------------------------------------------------------------------------

def run_health_checks(environment: str, skip_terraform: bool = False) -> HealthReport:
    """Run all health checks for the given environment and return a report."""
    config = ENVIRONMENT_CONFIGS.get(environment)
    if not config:
        raise ValueError(f"Unknown environment: {environment}. Choose from: {list(ENVIRONMENT_CONFIGS)}")

    report = HealthReport(
        environment=environment,
        overall_status="unknown",
        timestamp=datetime.utcnow().isoformat() + "Z",
    )

    logger.info("Running health checks for environment: %s", environment)

    checks = [
        lambda: check_application_health(config["app_url"]),
        lambda: check_prometheus_health(config["prometheus_url"]),
        lambda: check_grafana_health(config["grafana_url"]),
        lambda: check_elasticsearch_health(config["elasticsearch_url"]),
        lambda: check_alertmanager_health(config["alertmanager_url"]),
        lambda: check_http_endpoint("kibana", config.get("kibana_url", "http://localhost:5601/api/status")),
    ]

    if not skip_terraform:
        checks.append(
            lambda: check_terraform_state(
                config["terraform_bucket"],
                environment,
                config["aws_region"],
            )
        )

    for check_fn in checks:
        try:
            result = check_fn()
            report.add_result(result)
            icon = {"healthy": "OK", "degraded": "WARN", "unhealthy": "FAIL", "unknown": "??"}.get(result.status, "??")
            logger.info("[%s] %s — %s", icon, result.service.ljust(20), result.message)
        except Exception as exc:
            logger.exception("Unexpected error in health check: %s", exc)
            report.add_result(HealthResult(
                service="unknown",
                status="unknown",
                message=f"Check raised exception: {exc}",
            ))

    report.overall_status = report.compute_overall_status()
    return report


def print_report(report: HealthReport, output_format: str = "text") -> None:
    """Print the health report in the requested format."""
    if output_format == "json":
        print(json.dumps(report.to_dict(), indent=2))
        return

    # Human-readable text format
    width = 70
    print("=" * width)
    print(f"  Sanderson London — Infrastructure Health Report")
    print(f"  Environment : {report.environment}")
    print(f"  Timestamp   : {report.timestamp}")
    print(f"  Overall     : {report.overall_status.upper()}")
    print("=" * width)

    icons = {"healthy": "[OK  ]", "degraded": "[WARN]", "unhealthy": "[FAIL]", "unknown": "[????]"}
    for result in report.checks:
        icon = icons.get(result.status, "[????]")
        rtt = f"{result.response_time_ms:.1f}ms" if result.response_time_ms > 0 else "N/A"
        print(f"  {icon} {result.service:<22} {result.message:<35} ({rtt})")

    print("-" * width)
    healthy = report.summary.get("healthy", 0)
    total = len(report.checks)
    print(f"  {healthy}/{total} checks healthy  |  "
          f"{report.summary.get('degraded', 0)} degraded  |  "
          f"{report.summary.get('unhealthy', 0)} unhealthy")
    print("=" * width)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Sanderson London Infrastructure Health Check",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/health_check.py --env dev
  python scripts/health_check.py --env staging --format json
  python scripts/health_check.py --env prod --skip-terraform
        """,
    )
    parser.add_argument(
        "--env",
        choices=list(ENVIRONMENT_CONFIGS.keys()),
        default="dev",
        help="Target environment to check (default: dev)",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--skip-terraform",
        action="store_true",
        default=False,
        help="Skip Terraform state check (useful without AWS credentials)",
    )
    parser.add_argument(
        "--fail-on-degraded",
        action="store_true",
        default=False,
        help="Exit with code 1 if any check is degraded (not just unhealthy)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Enable verbose debug logging",
    )
    return parser.parse_args()


def main() -> int:
    """Main entry point. Returns exit code."""
    args = parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    try:
        report = run_health_checks(args.env, skip_terraform=args.skip_terraform)
    except ValueError as exc:
        logger.error("%s", exc)
        return 2

    print_report(report, output_format=args.format)

    # Exit codes: 0 = healthy, 1 = unhealthy/degraded (with flag), 2 = error
    if report.overall_status == "unhealthy":
        return 1
    if args.fail_on_degraded and report.overall_status == "degraded":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
