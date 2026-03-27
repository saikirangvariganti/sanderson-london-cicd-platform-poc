"""
Sanderson London — Deployment Validator
Validates Kubernetes manifests, Helm charts, Docker config, and Terraform modules
by reading files only. No live API calls, no cloud SDK calls.
"""

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

REPO_ROOT = Path(__file__).parent.parent


class DeploymentValidator:
    """Validates all deployment artefacts by static file inspection."""

    def __init__(self, repo_root: Path = REPO_ROOT):
        self.repo_root = repo_root
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passed: list[str] = []

    # ------------------------------------------------------------------
    # Kubernetes manifest validation
    # ------------------------------------------------------------------
    def validate_kubernetes_manifests(self) -> dict:
        """Validate Kubernetes YAML manifests for required fields."""
        results = {}
        k8s_dir = self.repo_root / "k8s"

        required_files = [
            "namespace.yaml",
            "deployment.yaml",
            "service.yaml",
            "ingress.yaml",
            "hpa.yaml",
        ]

        for filename in required_files:
            filepath = k8s_dir / filename
            if not filepath.exists():
                results[filename] = {"valid": False, "error": f"File not found: {filepath}"}
                self.errors.append(f"Missing k8s manifest: {filename}")
                continue

            content = filepath.read_text(encoding="utf-8")
            if yaml:
                try:
                    docs = list(yaml.safe_load_all(content))
                    results[filename] = {"valid": True, "documents": len(docs)}
                    self.passed.append(f"k8s/{filename} — valid YAML ({len(docs)} documents)")
                except yaml.YAMLError as exc:
                    results[filename] = {"valid": False, "error": str(exc)}
                    self.errors.append(f"Invalid YAML in k8s/{filename}: {exc}")
            else:
                # Fallback: basic text checks
                valid = "apiVersion" in content and "kind" in content
                results[filename] = {"valid": valid}

        # Validate deployment has replicas and containers
        deployment_path = k8s_dir / "deployment.yaml"
        if deployment_path.exists():
            content = deployment_path.read_text(encoding="utf-8")
            checks = {
                "has_replicas": "replicas:" in content,
                "has_containers": "containers:" in content,
                "has_liveness_probe": "livenessProbe:" in content,
                "has_readiness_probe": "readinessProbe:" in content,
                "has_resource_limits": "limits:" in content,
            }
            results["deployment_checks"] = checks
            for check, passed in checks.items():
                if not passed:
                    self.warnings.append(f"Deployment missing {check}")

        # Validate service has type
        service_path = k8s_dir / "service.yaml"
        if service_path.exists():
            content = service_path.read_text(encoding="utf-8")
            results["service_has_type"] = "type:" in content

        return results

    # ------------------------------------------------------------------
    # Helm chart validation
    # ------------------------------------------------------------------
    def validate_helm_chart(self) -> dict:
        """Validate Helm chart structure and required files."""
        results = {}
        helm_dir = self.repo_root / "helm" / "sanderson-app"

        chart_yaml = helm_dir / "Chart.yaml"
        if not chart_yaml.exists():
            self.errors.append("Missing helm/sanderson-app/Chart.yaml")
            return {"valid": False, "error": "Chart.yaml not found"}

        content = chart_yaml.read_text(encoding="utf-8")
        if yaml:
            try:
                chart_data = yaml.safe_load(content)
                results["name"] = chart_data.get("name")
                results["version"] = chart_data.get("version")
                results["app_version"] = chart_data.get("appVersion")
                results["valid"] = bool(results["name"] and results["version"])
                self.passed.append(f"Chart.yaml valid: {results['name']} v{results['version']}")
            except yaml.YAMLError as exc:
                results["valid"] = False
                results["error"] = str(exc)
                self.errors.append(f"Invalid Chart.yaml: {exc}")
        else:
            results["valid"] = "name:" in content and "version:" in content

        # Check values.yaml
        values_path = helm_dir / "values.yaml"
        results["values_yaml_exists"] = values_path.exists()
        if values_path.exists():
            self.passed.append("helm/values.yaml exists")

        # Check templates directory
        templates_dir = helm_dir / "templates"
        results["templates_dir_exists"] = templates_dir.exists()
        if templates_dir.exists():
            template_files = list(templates_dir.glob("*.yaml"))
            results["template_count"] = len(template_files)
            results["template_files"] = [f.name for f in template_files]
            if template_files:
                self.passed.append(f"Helm templates: {len(template_files)} files")
            else:
                self.warnings.append("Helm templates/ directory is empty")

        return results

    # ------------------------------------------------------------------
    # Docker configuration validation
    # ------------------------------------------------------------------
    def validate_docker_config(self) -> dict:
        """Validate Dockerfile and docker-compose.yml."""
        results = {}

        # Validate Dockerfile
        dockerfile_path = self.repo_root / "app" / "Dockerfile"
        if not dockerfile_path.exists():
            self.errors.append("Missing app/Dockerfile")
            results["dockerfile"] = {"valid": False}
        else:
            content = dockerfile_path.read_text(encoding="utf-8")
            results["dockerfile"] = {
                "valid": True,
                "has_from": "FROM " in content,
                "has_expose": "EXPOSE" in content,
                "has_cmd": "CMD" in content or "ENTRYPOINT" in content,
                "is_multistage": content.count("FROM ") > 1,
                "has_healthcheck": "HEALTHCHECK" in content,
            }
            self.passed.append("Dockerfile: valid")

        # Validate docker-compose.yml
        compose_path = self.repo_root / "docker-compose.yml"
        if not compose_path.exists():
            self.errors.append("Missing docker-compose.yml")
            results["docker_compose"] = {"valid": False}
        else:
            content = compose_path.read_text(encoding="utf-8")
            if yaml:
                try:
                    compose_data = yaml.safe_load(content)
                    services = compose_data.get("services", {})
                    results["docker_compose"] = {
                        "valid": True,
                        "services": list(services.keys()),
                        "service_count": len(services),
                    }
                    self.passed.append(f"docker-compose.yml: {len(services)} services")
                except yaml.YAMLError as exc:
                    results["docker_compose"] = {"valid": False, "error": str(exc)}
                    self.errors.append(f"Invalid docker-compose.yml: {exc}")
            else:
                results["docker_compose"] = {"valid": "services:" in content}

        return results

    # ------------------------------------------------------------------
    # Terraform module validation
    # ------------------------------------------------------------------
    def validate_terraform_modules(self) -> dict:
        """Validate Terraform module structure."""
        results = {}
        tf_dir = self.repo_root / "terraform"

        modules = ["networking", "compute"]
        for module in modules:
            module_dir = tf_dir / "modules" / module
            module_results = {}

            for tf_file in ["main.tf", "variables.tf", "outputs.tf"]:
                filepath = module_dir / tf_file
                module_results[tf_file] = filepath.exists()
                if filepath.exists():
                    content = filepath.read_text(encoding="utf-8")
                    module_results[f"{tf_file}_size"] = len(content)
                    # Basic HCL syntax check
                    module_results[f"{tf_file}_has_blocks"] = (
                        "resource " in content
                        or "variable " in content
                        or "output " in content
                        or "module " in content
                        or "locals " in content
                        or "data " in content
                        or "terraform " in content
                    )

            results[module] = module_results

            if all(module_results.get(f) for f in ["main.tf", "variables.tf", "outputs.tf"]):
                self.passed.append(f"Terraform module '{module}': all 3 files present")
            else:
                missing = [f for f in ["main.tf", "variables.tf", "outputs.tf"] if not module_results.get(f)]
                self.warnings.append(f"Terraform module '{module}' missing: {missing}")

        # Check environments/dev
        dev_dir = tf_dir / "environments" / "dev"
        for tf_file in ["main.tf", "variables.tf"]:
            filepath = dev_dir / tf_file
            results[f"env_dev_{tf_file}"] = filepath.exists()

        return results

    # ------------------------------------------------------------------
    # Run all validations
    # ------------------------------------------------------------------
    def run_all_validations(self) -> dict:
        """Run all validation checks and return consolidated report."""
        report = {
            "k8s": self.validate_kubernetes_manifests(),
            "helm": self.validate_helm_chart(),
            "docker": self.validate_docker_config(),
            "terraform": self.validate_terraform_modules(),
            "summary": {},
        }

        report["summary"] = {
            "passed": len(self.passed),
            "warnings": len(self.warnings),
            "errors": len(self.errors),
            "passed_checks": self.passed,
            "warning_checks": self.warnings,
            "error_checks": self.errors,
            "overall_status": "PASS" if not self.errors else "FAIL",
        }

        return report

    def print_report(self, report: dict) -> None:
        """Print a formatted validation report to stdout."""
        summary = report["summary"]
        print("\n" + "=" * 60)
        print("SANDERSON LONDON — DEPLOYMENT VALIDATION REPORT")
        print("=" * 60)
        print(f"Overall Status: {summary['overall_status']}")
        print(f"Passed:   {summary['passed']}")
        print(f"Warnings: {summary['warnings']}")
        print(f"Errors:   {summary['errors']}")

        if summary["error_checks"]:
            print("\n[ERRORS]")
            for err in summary["error_checks"]:
                print(f"  x {err}")

        if summary["warning_checks"]:
            print("\n[WARNINGS]")
            for warn in summary["warning_checks"]:
                print(f"  ! {warn}")

        if summary["passed_checks"]:
            print("\n[PASSED]")
            for p in summary["passed_checks"]:
                print(f"  v {p}")

        print("=" * 60 + "\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Sanderson London Deployment Validator")
    parser.add_argument("--validate-all", action="store_true", help="Run all validations")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    validator = DeploymentValidator()
    report = validator.run_all_validations()

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        validator.print_report(report)

    if report["summary"]["overall_status"] == "FAIL":
        sys.exit(1)
