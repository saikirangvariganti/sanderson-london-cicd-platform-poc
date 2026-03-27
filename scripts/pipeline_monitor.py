"""
Sanderson London — Pipeline Monitor
Monitors CI/CD pipeline health by inspecting local configuration files.
No live API calls, no cloud SDK calls — reads files only.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

REPO_ROOT = Path(__file__).parent.parent


class PipelineMonitor:
    """Monitors pipeline health and deployment status via static file inspection."""

    def __init__(self, repo_root: Path = REPO_ROOT):
        self.repo_root = repo_root
        self._status_cache: dict = {}

    # ------------------------------------------------------------------
    # Pipeline health
    # ------------------------------------------------------------------
    def check_pipeline_health(self) -> dict:
        """Check the health of CI/CD pipeline configuration files."""
        health = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "checks": {},
            "overall_healthy": True,
        }

        # Check GitHub Actions workflow exists
        workflow_path = self.repo_root / ".github" / "workflows" / "ci-cd.yml"
        if workflow_path.exists():
            content = workflow_path.read_text(encoding="utf-8")
            if yaml:
                try:
                    pipeline_data = yaml.safe_load(content)
                    # PyYAML parses 'on:' as Python boolean True
                    trigger = pipeline_data.get("on", pipeline_data.get(True, {}))
                    jobs = pipeline_data.get("jobs", {})
                    health["checks"]["github_actions"] = {
                        "status": "healthy",
                        "workflow_file": str(workflow_path.relative_to(self.repo_root)),
                        "job_count": len(jobs),
                        "jobs": list(jobs.keys()),
                        "has_trigger": bool(trigger),
                    }
                except yaml.YAMLError as exc:
                    health["checks"]["github_actions"] = {
                        "status": "unhealthy",
                        "error": str(exc),
                    }
                    health["overall_healthy"] = False
            else:
                health["checks"]["github_actions"] = {
                    "status": "healthy" if "jobs:" in content else "warning",
                    "workflow_file": str(workflow_path.relative_to(self.repo_root)),
                }
        else:
            health["checks"]["github_actions"] = {
                "status": "missing",
                "error": "CI/CD workflow file not found",
            }
            health["overall_healthy"] = False

        # Check Helm chart is valid
        chart_path = self.repo_root / "helm" / "sanderson-app" / "Chart.yaml"
        if chart_path.exists():
            content = chart_path.read_text(encoding="utf-8")
            health["checks"]["helm_chart"] = {
                "status": "healthy",
                "chart_file": "helm/sanderson-app/Chart.yaml",
                "has_version": "version:" in content,
                "has_name": "name:" in content,
            }
        else:
            health["checks"]["helm_chart"] = {"status": "missing"}
            health["overall_healthy"] = False

        # Check Dockerfile
        dockerfile_path = self.repo_root / "app" / "Dockerfile"
        health["checks"]["dockerfile"] = {
            "status": "healthy" if dockerfile_path.exists() else "missing",
            "path": "app/Dockerfile",
        }
        if not dockerfile_path.exists():
            health["overall_healthy"] = False

        # Check Terraform modules
        tf_modules = ["networking", "compute"]
        tf_health = {}
        for module in tf_modules:
            module_path = self.repo_root / "terraform" / "modules" / module / "main.tf"
            tf_health[module] = "healthy" if module_path.exists() else "missing"
            if not module_path.exists():
                health["overall_healthy"] = False

        health["checks"]["terraform"] = {"status": "healthy" if all(v == "healthy" for v in tf_health.values()) else "degraded", "modules": tf_health}

        return health

    # ------------------------------------------------------------------
    # Deployment status
    # ------------------------------------------------------------------
    def get_deployment_status(self) -> dict:
        """Return current deployment status based on manifest inspection."""
        status = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "environments": {},
        }

        # Read Kubernetes deployment manifest
        deployment_path = self.repo_root / "k8s" / "deployment.yaml"
        if deployment_path.exists():
            content = deployment_path.read_text(encoding="utf-8")
            if yaml:
                try:
                    docs = list(yaml.safe_load_all(content))
                    for doc in docs:
                        if doc and doc.get("kind") == "Deployment":
                            spec = doc.get("spec", {})
                            template_spec = spec.get("template", {}).get("spec", {})
                            containers = template_spec.get("containers", [])
                            image = containers[0].get("image", "unknown") if containers else "unknown"
                            status["environments"]["kubernetes"] = {
                                "replicas_desired": spec.get("replicas", 1),
                                "image": image,
                                "namespace": doc.get("metadata", {}).get("namespace", "unknown"),
                                "strategy": spec.get("strategy", {}).get("type", "RollingUpdate"),
                            }
                except yaml.YAMLError:
                    status["environments"]["kubernetes"] = {"error": "Invalid YAML"}
            else:
                status["environments"]["kubernetes"] = {
                    "manifest_exists": True,
                    "has_replicas": "replicas:" in content,
                }
        else:
            status["environments"]["kubernetes"] = {"manifest_exists": False}

        # Read Helm values
        values_path = self.repo_root / "helm" / "sanderson-app" / "values.yaml"
        if values_path.exists():
            content = values_path.read_text(encoding="utf-8")
            if yaml:
                try:
                    values = yaml.safe_load(content)
                    status["environments"]["helm"] = {
                        "replica_count": values.get("replicaCount", 1),
                        "image": f"{values.get('image', {}).get('repository', 'unknown')}:{values.get('image', {}).get('tag', 'latest')}",
                        "autoscaling_enabled": values.get("autoscaling", {}).get("enabled", False),
                        "max_replicas": values.get("autoscaling", {}).get("maxReplicas", 1),
                    }
                except yaml.YAMLError:
                    status["environments"]["helm"] = {"error": "Invalid YAML"}

        return status

    # ------------------------------------------------------------------
    # Environment config validation
    # ------------------------------------------------------------------
    def validate_environment_config(self, environment: str = "dev") -> dict:
        """Validate environment-specific configuration files."""
        result = {
            "environment": environment,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "valid": True,
            "checks": {},
        }

        # Validate Terraform environment
        tf_env_dir = self.repo_root / "terraform" / "environments" / environment
        tf_main = tf_env_dir / "main.tf"
        tf_vars = tf_env_dir / "variables.tf"

        result["checks"]["terraform_env"] = {
            "main_tf": tf_main.exists(),
            "variables_tf": tf_vars.exists(),
            "path": str(tf_env_dir.relative_to(self.repo_root)),
        }

        if not tf_main.exists():
            result["valid"] = False

        # Validate Ansible inventory
        inventory_path = self.repo_root / "ansible" / "inventory" / "hosts.ini"
        result["checks"]["ansible_inventory"] = {
            "exists": inventory_path.exists(),
            "path": "ansible/inventory/hosts.ini",
        }

        # Validate monitoring configuration
        prometheus_path = self.repo_root / "monitoring" / "prometheus" / "prometheus.yml"
        result["checks"]["prometheus"] = {
            "config_exists": prometheus_path.exists(),
            "path": "monitoring/prometheus/prometheus.yml",
        }

        if prometheus_path.exists():
            content = prometheus_path.read_text(encoding="utf-8")
            result["checks"]["prometheus"]["has_scrape_configs"] = "scrape_configs:" in content

        # Check compose file
        compose_path = self.repo_root / "docker-compose.yml"
        result["checks"]["docker_compose"] = {
            "exists": compose_path.exists(),
        }

        return result

    def print_status(self) -> None:
        """Print a formatted pipeline status report."""
        health = self.check_pipeline_health()
        deployment = self.get_deployment_status()
        env_config = self.validate_environment_config()

        print("\n" + "=" * 60)
        print("SANDERSON LONDON — PIPELINE MONITOR STATUS")
        print("=" * 60)
        print(f"Timestamp: {health['timestamp']}")
        print(f"Overall Health: {'HEALTHY' if health['overall_healthy'] else 'DEGRADED'}")
        print("\n[Pipeline Checks]")
        for name, check in health["checks"].items():
            status = check.get("status", "unknown")
            print(f"  {name}: {status.upper()}")

        print("\n[Deployment Status]")
        for env, info in deployment["environments"].items():
            print(f"  {env}: {json.dumps(info, indent=4)}")

        print("\n[Environment Config — dev]")
        for check_name, check_val in env_config["checks"].items():
            print(f"  {check_name}: {check_val}")

        print("=" * 60 + "\n")


if __name__ == "__main__":
    monitor = PipelineMonitor()
    monitor.print_status()
