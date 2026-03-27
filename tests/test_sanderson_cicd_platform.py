"""
Sanderson London CI/CD Platform — Test Suite
============================================
80+ pytest tests covering:
- File existence checks
- Terraform module content inspection
- Ansible playbook structure
- Kubernetes manifest validation
- Docker/docker-compose verification
- GitHub Actions pipeline jobs
- Monitoring configuration
- Scripts and health check functions
- requirements.txt packages

No live cloud calls, no external imports beyond stdlib + pytest.
"""

import json
import os
import re
from pathlib import Path

import pytest
import yaml

# ---------------------------------------------------------------------------
# Repository root (parent of tests/)
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).parent.parent

# ---------------------------------------------------------------------------
# Helper: read file with utf-8
# ---------------------------------------------------------------------------

def read_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_yaml(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_yaml_all(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return list(yaml.safe_load_all(f))


def read_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


# =============================================================================
# 1. FILE EXISTENCE TESTS
# =============================================================================

class TestFileExistence:
    """Verify all required files exist in the repository."""

    def test_readme_exists(self):
        assert (REPO_ROOT / "README.md").exists()

    # Terraform
    def test_tf_networking_main_exists(self):
        assert (REPO_ROOT / "terraform/modules/networking/main.tf").exists()

    def test_tf_networking_variables_exists(self):
        assert (REPO_ROOT / "terraform/modules/networking/variables.tf").exists()

    def test_tf_networking_outputs_exists(self):
        assert (REPO_ROOT / "terraform/modules/networking/outputs.tf").exists()

    def test_tf_compute_main_exists(self):
        assert (REPO_ROOT / "terraform/modules/compute/main.tf").exists()

    def test_tf_compute_variables_exists(self):
        assert (REPO_ROOT / "terraform/modules/compute/variables.tf").exists()

    def test_tf_dev_main_exists(self):
        assert (REPO_ROOT / "terraform/environments/dev/main.tf").exists()

    def test_tf_dev_variables_exists(self):
        assert (REPO_ROOT / "terraform/environments/dev/variables.tf").exists()

    # Ansible
    def test_ansible_configure_monitoring_exists(self):
        assert (REPO_ROOT / "ansible/playbooks/configure_monitoring.yml").exists()

    def test_ansible_deploy_application_exists(self):
        assert (REPO_ROOT / "ansible/playbooks/deploy_application.yml").exists()

    def test_ansible_inventory_exists(self):
        assert (REPO_ROOT / "ansible/inventory/hosts.yml").exists()

    # Kubernetes
    def test_k8s_deployment_exists(self):
        assert (REPO_ROOT / "kubernetes/manifests/deployment.yaml").exists()

    def test_k8s_service_exists(self):
        assert (REPO_ROOT / "kubernetes/manifests/service.yaml").exists()

    def test_helm_values_exists(self):
        assert (REPO_ROOT / "kubernetes/helm/values.yaml").exists()

    # Docker
    def test_dockerfile_exists(self):
        assert (REPO_ROOT / "docker/Dockerfile").exists()

    def test_docker_compose_exists(self):
        assert (REPO_ROOT / "docker/docker-compose.yml").exists()

    # GitHub Actions
    def test_github_actions_pipeline_exists(self):
        assert (REPO_ROOT / ".github/workflows/ci-cd-pipeline.yml").exists()

    # Monitoring
    def test_prometheus_config_exists(self):
        assert (REPO_ROOT / "monitoring/prometheus.yml").exists()

    def test_grafana_dashboard_exists(self):
        assert (REPO_ROOT / "monitoring/grafana-dashboard.json").exists()

    # Scripts
    def test_health_check_script_exists(self):
        assert (REPO_ROOT / "scripts/health_check.py").exists()

    # Requirements
    def test_requirements_txt_exists(self):
        assert (REPO_ROOT / "requirements.txt").exists()


# =============================================================================
# 2. README TESTS
# =============================================================================

class TestReadme:
    """Verify README.md covers platform architecture and key topics."""

    @pytest.fixture(scope="class")
    def readme(self):
        return read_file(REPO_ROOT / "README.md")

    def test_readme_has_title(self, readme):
        assert "Sanderson London" in readme

    def test_readme_has_architecture_section(self, readme):
        assert "Architecture" in readme or "architecture" in readme

    def test_readme_mentions_cicd(self, readme):
        content_lower = readme.lower()
        assert "ci/cd" in content_lower or "pipeline" in content_lower

    def test_readme_mentions_terraform(self, readme):
        assert "Terraform" in readme or "terraform" in readme

    def test_readme_mentions_ansible(self, readme):
        assert "Ansible" in readme or "ansible" in readme

    def test_readme_mentions_kubernetes(self, readme):
        assert "Kubernetes" in readme or "kubernetes" in readme or "EKS" in readme

    def test_readme_mentions_docker(self, readme):
        assert "Docker" in readme or "docker" in readme

    def test_readme_mentions_prometheus(self, readme):
        assert "Prometheus" in readme

    def test_readme_mentions_grafana(self, readme):
        assert "Grafana" in readme

    def test_readme_mentions_elk_or_elasticsearch(self, readme):
        assert "Elasticsearch" in readme or "ELK" in readme

    def test_readme_mentions_github_actions(self, readme):
        assert "GitHub Actions" in readme or "GitHub" in readme

    def test_readme_has_structure_section(self, readme):
        assert "Structure" in readme or "structure" in readme

    def test_readme_not_empty(self, readme):
        assert len(readme.strip()) > 500


# =============================================================================
# 3. TERRAFORM TESTS
# =============================================================================

class TestTerraformNetworking:
    """Verify networking module Terraform files."""

    @pytest.fixture(scope="class")
    def main_tf(self):
        return read_file(REPO_ROOT / "terraform/modules/networking/main.tf")

    @pytest.fixture(scope="class")
    def variables_tf(self):
        return read_file(REPO_ROOT / "terraform/modules/networking/variables.tf")

    @pytest.fixture(scope="class")
    def outputs_tf(self):
        return read_file(REPO_ROOT / "terraform/modules/networking/outputs.tf")

    def test_networking_has_vpc_resource(self, main_tf):
        assert "aws_vpc" in main_tf

    def test_networking_has_public_subnet(self, main_tf):
        assert "aws_subnet" in main_tf and "public" in main_tf

    def test_networking_has_private_subnet(self, main_tf):
        assert "aws_subnet" in main_tf and "private" in main_tf

    def test_networking_has_internet_gateway(self, main_tf):
        assert "aws_internet_gateway" in main_tf

    def test_networking_has_nat_gateway(self, main_tf):
        assert "aws_nat_gateway" in main_tf

    def test_networking_has_route_table(self, main_tf):
        assert "aws_route_table" in main_tf

    def test_networking_has_security_group(self, main_tf):
        assert "aws_security_group" in main_tf

    def test_networking_has_required_version(self, main_tf):
        assert "required_version" in main_tf

    def test_networking_has_aws_provider(self, main_tf):
        assert "hashicorp/aws" in main_tf

    def test_networking_variables_has_vpc_cidr(self, variables_tf):
        assert "vpc_cidr" in variables_tf

    def test_networking_variables_has_project_name(self, variables_tf):
        assert "project_name" in variables_tf

    def test_networking_variables_has_environment(self, variables_tf):
        assert "environment" in variables_tf

    def test_networking_variables_has_availability_zones(self, variables_tf):
        assert "availability_zones" in variables_tf

    def test_networking_outputs_has_vpc_id(self, outputs_tf):
        assert "vpc_id" in outputs_tf

    def test_networking_outputs_has_subnet_ids(self, outputs_tf):
        assert "subnet_ids" in outputs_tf

    def test_networking_outputs_has_security_group(self, outputs_tf):
        assert "security_group" in outputs_tf


class TestTerraformCompute:
    """Verify compute module Terraform files."""

    @pytest.fixture(scope="class")
    def main_tf(self):
        return read_file(REPO_ROOT / "terraform/modules/compute/main.tf")

    @pytest.fixture(scope="class")
    def variables_tf(self):
        return read_file(REPO_ROOT / "terraform/modules/compute/variables.tf")

    def test_compute_has_ec2_instance_resource(self, main_tf):
        assert "aws_instance" in main_tf

    def test_compute_has_iam_role(self, main_tf):
        assert "aws_iam_role" in main_tf

    def test_compute_has_key_pair(self, main_tf):
        assert "aws_key_pair" in main_tf

    def test_compute_has_cloudwatch_alarm(self, main_tf):
        assert "aws_cloudwatch_metric_alarm" in main_tf

    def test_compute_has_instance_profile(self, main_tf):
        assert "aws_iam_instance_profile" in main_tf

    def test_compute_variables_has_instance_type(self, variables_tf):
        assert "instance_type" in variables_tf

    def test_compute_variables_has_ami_id(self, variables_tf):
        assert "ami_id" in variables_tf

    def test_compute_variables_has_app_node_count(self, variables_tf):
        assert "app_node_count" in variables_tf

    def test_compute_variables_has_environment(self, variables_tf):
        assert "environment" in variables_tf

    def test_compute_tags_ansible_managed(self, main_tf):
        assert "AnsibleManaged" in main_tf or "ansible" in main_tf.lower()


class TestTerraformDevEnvironment:
    """Verify dev environment root module."""

    @pytest.fixture(scope="class")
    def main_tf(self):
        return read_file(REPO_ROOT / "terraform/environments/dev/main.tf")

    @pytest.fixture(scope="class")
    def variables_tf(self):
        return read_file(REPO_ROOT / "terraform/environments/dev/variables.tf")

    def test_dev_uses_networking_module(self, main_tf):
        assert "module" in main_tf and "networking" in main_tf

    def test_dev_uses_compute_module(self, main_tf):
        assert "module" in main_tf and "compute" in main_tf

    def test_dev_has_s3_backend(self, main_tf):
        assert "backend" in main_tf and "s3" in main_tf

    def test_dev_has_aws_provider(self, main_tf):
        assert 'provider "aws"' in main_tf or "provider" in main_tf

    def test_dev_has_sns_topic(self, main_tf):
        assert "aws_sns_topic" in main_tf

    def test_dev_variables_has_environment(self, variables_tf):
        assert "environment" in variables_tf

    def test_dev_variables_has_aws_region(self, variables_tf):
        assert "aws_region" in variables_tf


# =============================================================================
# 4. ANSIBLE TESTS
# =============================================================================

class TestAnsibleConfigureMonitoring:
    """Verify configure_monitoring.yml playbook."""

    @pytest.fixture(scope="class")
    def playbook(self):
        return read_file(REPO_ROOT / "ansible/playbooks/configure_monitoring.yml")

    def test_playbook_is_valid_yaml(self):
        content = read_yaml_all(REPO_ROOT / "ansible/playbooks/configure_monitoring.yml")
        assert isinstance(content, list)
        assert len(content) > 0

    def test_playbook_has_hosts_key(self, playbook):
        assert "hosts:" in playbook

    def test_playbook_has_tasks(self, playbook):
        assert "tasks:" in playbook

    def test_playbook_installs_prometheus(self, playbook):
        assert "prometheus" in playbook.lower()

    def test_playbook_installs_grafana(self, playbook):
        assert "grafana" in playbook.lower()

    def test_playbook_installs_node_exporter(self, playbook):
        assert "node_exporter" in playbook or "node-exporter" in playbook

    def test_playbook_installs_elasticsearch(self, playbook):
        assert "elasticsearch" in playbook.lower()

    def test_playbook_installs_kibana(self, playbook):
        assert "kibana" in playbook.lower()

    def test_playbook_installs_alertmanager(self, playbook):
        assert "alertmanager" in playbook.lower()

    def test_playbook_has_handlers(self, playbook):
        assert "handlers:" in playbook

    def test_playbook_has_become_true(self, playbook):
        assert "become: true" in playbook

    def test_playbook_has_systemd_tasks(self, playbook):
        assert "systemd" in playbook


class TestAnsibleDeployApplication:
    """Verify deploy_application.yml playbook."""

    @pytest.fixture(scope="class")
    def playbook(self):
        return read_file(REPO_ROOT / "ansible/playbooks/deploy_application.yml")

    def test_playbook_is_valid_yaml(self):
        content = read_yaml_all(REPO_ROOT / "ansible/playbooks/deploy_application.yml")
        assert isinstance(content, list)
        assert len(content) > 0

    def test_playbook_targets_app_nodes(self, playbook):
        assert "app_nodes" in playbook

    def test_playbook_has_tasks(self, playbook):
        assert "tasks:" in playbook

    def test_playbook_pulls_docker_image(self, playbook):
        assert "docker" in playbook.lower() or "container" in playbook.lower()

    def test_playbook_has_health_check(self, playbook):
        assert "health" in playbook.lower()

    def test_playbook_has_rollback(self, playbook):
        assert "rollback" in playbook.lower()

    def test_playbook_has_rescue_block(self, playbook):
        assert "rescue:" in playbook

    def test_playbook_has_serial_deployment(self, playbook):
        assert "serial" in playbook


class TestAnsibleInventory:
    """Verify inventory/hosts.yml."""

    @pytest.fixture(scope="class")
    def inventory(self):
        return read_yaml(REPO_ROOT / "ansible/inventory/hosts.yml")

    def test_inventory_is_dict(self, inventory):
        assert isinstance(inventory, dict)

    def test_inventory_has_all_group(self, inventory):
        assert "all" in inventory

    def test_inventory_has_children(self, inventory):
        assert "children" in inventory["all"]

    def test_inventory_has_app_nodes_group(self, inventory):
        children = inventory["all"]["children"]
        # app_nodes may be nested under dev/staging/production
        content = str(inventory)
        assert "app_nodes" in content

    def test_inventory_has_monitoring_group(self, inventory):
        content = str(inventory)
        assert "monitoring" in content

    def test_inventory_has_ansible_user(self, inventory):
        content = str(inventory)
        assert "ansible_user" in content

    def test_inventory_has_dev_environment(self, inventory):
        content = str(inventory)
        assert "dev" in content


# =============================================================================
# 5. KUBERNETES TESTS
# =============================================================================

class TestKubernetesDeployment:
    """Verify kubernetes/manifests/deployment.yaml."""

    @pytest.fixture(scope="class")
    def docs(self):
        return read_yaml_all(REPO_ROOT / "kubernetes/manifests/deployment.yaml")

    @pytest.fixture(scope="class")
    def deployment(self, docs):
        return next((d for d in docs if d and d.get("kind") == "Deployment"), None)

    def test_file_has_deployment_resource(self, deployment):
        assert deployment is not None

    def test_deployment_has_api_version(self, deployment):
        assert deployment.get("apiVersion") == "apps/v1"

    def test_deployment_has_metadata(self, deployment):
        assert "metadata" in deployment

    def test_deployment_has_spec(self, deployment):
        assert "spec" in deployment

    def test_deployment_has_replicas(self, deployment):
        assert deployment["spec"].get("replicas") is not None

    def test_deployment_has_selector(self, deployment):
        assert "selector" in deployment["spec"]

    def test_deployment_has_template(self, deployment):
        assert "template" in deployment["spec"]

    def test_deployment_has_containers(self, deployment):
        containers = deployment["spec"]["template"]["spec"].get("containers", [])
        assert len(containers) > 0

    def test_deployment_has_image(self, deployment):
        containers = deployment["spec"]["template"]["spec"]["containers"]
        assert all("image" in c for c in containers)

    def test_deployment_has_resource_limits(self, deployment):
        containers = deployment["spec"]["template"]["spec"]["containers"]
        for c in containers:
            assert "resources" in c
            assert "limits" in c["resources"]

    def test_deployment_has_liveness_probe(self, deployment):
        containers = deployment["spec"]["template"]["spec"]["containers"]
        assert any("livenessProbe" in c for c in containers)

    def test_deployment_has_readiness_probe(self, deployment):
        containers = deployment["spec"]["template"]["spec"]["containers"]
        assert any("readinessProbe" in c for c in containers)

    def test_deployment_has_hpa(self, docs):
        hpa = next((d for d in docs if d and d.get("kind") == "HorizontalPodAutoscaler"), None)
        assert hpa is not None

    def test_deployment_has_pdb(self, docs):
        pdb = next((d for d in docs if d and d.get("kind") == "PodDisruptionBudget"), None)
        assert pdb is not None

    def test_deployment_non_root_security_context(self, deployment):
        security = deployment["spec"]["template"]["spec"].get("securityContext", {})
        assert security.get("runAsNonRoot") is True


class TestKubernetesService:
    """Verify kubernetes/manifests/service.yaml."""

    @pytest.fixture(scope="class")
    def docs(self):
        return read_yaml_all(REPO_ROOT / "kubernetes/manifests/service.yaml")

    @pytest.fixture(scope="class")
    def service(self, docs):
        return next((d for d in docs if d and d.get("kind") == "Service"), None)

    def test_file_has_service_resource(self, service):
        assert service is not None

    def test_service_api_version(self, service):
        assert service.get("apiVersion") == "v1"

    def test_service_has_selector(self, service):
        assert "selector" in service.get("spec", {})

    def test_service_has_ports(self, service):
        ports = service.get("spec", {}).get("ports", [])
        assert len(ports) > 0

    def test_service_has_http_port(self, service):
        ports = service.get("spec", {}).get("ports", [])
        port_numbers = [p.get("port") for p in ports]
        assert 80 in port_numbers or 8080 in port_numbers

    def test_file_has_ingress_resource(self, docs):
        ingress = next((d for d in docs if d and d.get("kind") == "Ingress"), None)
        assert ingress is not None

    def test_file_has_network_policy(self, docs):
        netpol = next((d for d in docs if d and d.get("kind") == "NetworkPolicy"), None)
        assert netpol is not None


class TestHelmValues:
    """Verify kubernetes/helm/values.yaml."""

    @pytest.fixture(scope="class")
    def values(self):
        return read_yaml(REPO_ROOT / "kubernetes/helm/values.yaml")

    def test_values_is_dict(self, values):
        assert isinstance(values, dict)

    def test_values_has_app_section(self, values):
        assert "app" in values

    def test_values_app_has_image(self, values):
        assert "image" in values["app"]

    def test_values_app_has_replica_count(self, values):
        assert "replicaCount" in values["app"]

    def test_values_app_has_resources(self, values):
        assert "resources" in values["app"]

    def test_values_has_autoscaling(self, values):
        assert "autoscaling" in values["app"]

    def test_values_has_monitoring_section(self, values):
        assert "monitoring" in values

    def test_values_has_ingress(self, values):
        assert "ingress" in values["app"]

    def test_values_has_global_section(self, values):
        assert "global" in values


# =============================================================================
# 6. DOCKER TESTS
# =============================================================================

class TestDockerfile:
    """Verify docker/Dockerfile."""

    @pytest.fixture(scope="class")
    def dockerfile(self):
        return read_file(REPO_ROOT / "docker/Dockerfile")

    def test_dockerfile_has_from(self, dockerfile):
        assert "FROM" in dockerfile

    def test_dockerfile_uses_python(self, dockerfile):
        assert "python" in dockerfile.lower()

    def test_dockerfile_is_multi_stage(self, dockerfile):
        from_count = dockerfile.count("FROM ")
        assert from_count >= 2, f"Expected multi-stage build (2+ FROM), got {from_count}"

    def test_dockerfile_has_workdir(self, dockerfile):
        assert "WORKDIR" in dockerfile

    def test_dockerfile_has_expose(self, dockerfile):
        assert "EXPOSE" in dockerfile

    def test_dockerfile_exposes_port_8080(self, dockerfile):
        assert "8080" in dockerfile

    def test_dockerfile_has_healthcheck(self, dockerfile):
        assert "HEALTHCHECK" in dockerfile

    def test_dockerfile_has_non_root_user(self, dockerfile):
        assert "USER" in dockerfile
        # Should not run as root
        lines = [l.strip() for l in dockerfile.splitlines() if l.strip().startswith("USER")]
        assert any("root" not in l.lower() for l in lines)

    def test_dockerfile_has_copy_requirements(self, dockerfile):
        assert "requirements.txt" in dockerfile or "COPY" in dockerfile

    def test_dockerfile_has_labels(self, dockerfile):
        assert "LABEL" in dockerfile


class TestDockerCompose:
    """Verify docker/docker-compose.yml."""

    @pytest.fixture(scope="class")
    def compose(self):
        return read_yaml(REPO_ROOT / "docker/docker-compose.yml")

    def test_compose_has_services(self, compose):
        assert "services" in compose

    def test_compose_has_app_service(self, compose):
        assert "app" in compose["services"]

    def test_compose_has_prometheus_service(self, compose):
        assert "prometheus" in compose["services"]

    def test_compose_has_grafana_service(self, compose):
        assert "grafana" in compose["services"]

    def test_compose_has_elasticsearch_service(self, compose):
        assert "elasticsearch" in compose["services"]

    def test_compose_has_kibana_service(self, compose):
        assert "kibana" in compose["services"]

    def test_compose_has_postgres_service(self, compose):
        assert "postgres" in compose["services"]

    def test_compose_has_volumes(self, compose):
        assert "volumes" in compose

    def test_compose_has_networks(self, compose):
        assert "networks" in compose

    def test_compose_prometheus_uses_config(self, compose):
        prometheus_svc = compose["services"].get("prometheus", {})
        vols = prometheus_svc.get("volumes", [])
        has_config = any("prometheus" in str(v) for v in vols)
        # Check via config file reference or image
        assert has_config or "prometheus" in str(prometheus_svc).lower()

    def test_compose_app_has_healthcheck(self, compose):
        app_svc = compose["services"].get("app", {})
        assert "healthcheck" in app_svc

    def test_compose_has_node_exporter(self, compose):
        services_lower = [s.lower() for s in compose["services"]]
        assert any("node" in s for s in services_lower)


# =============================================================================
# 7. GITHUB ACTIONS PIPELINE TESTS
# =============================================================================

class TestGitHubActionsWorkflow:
    """Verify .github/workflows/ci-cd-pipeline.yml."""

    @pytest.fixture(scope="class")
    def workflow(self):
        return read_yaml(REPO_ROOT / ".github/workflows/ci-cd-pipeline.yml")

    @pytest.fixture(scope="class")
    def workflow_text(self):
        return read_file(REPO_ROOT / ".github/workflows/ci-cd-pipeline.yml")

    def test_workflow_is_dict(self, workflow):
        assert isinstance(workflow, dict)

    def test_workflow_has_name(self, workflow):
        assert "name" in workflow

    def test_workflow_has_on_trigger(self, workflow):
        # PyYAML parses bare `on:` as boolean True key
        assert "on" in workflow or True in workflow

    def test_workflow_triggers_on_push(self, workflow):
        # `on:` is parsed as True by PyYAML; fall back to text search
        on = workflow.get("on", workflow.get(True, {}))
        assert "push" in on

    def test_workflow_triggers_on_pr(self, workflow):
        on = workflow.get("on", workflow.get(True, {}))
        assert "pull_request" in on

    def test_workflow_has_jobs(self, workflow):
        assert "jobs" in workflow
        assert len(workflow["jobs"]) > 0

    def test_workflow_has_lint_job(self, workflow):
        jobs = workflow.get("jobs", {})
        assert "lint" in jobs

    def test_workflow_has_test_job(self, workflow):
        jobs = workflow.get("jobs", {})
        assert "test" in jobs

    def test_workflow_has_build_job(self, workflow):
        jobs = workflow.get("jobs", {})
        assert "build" in jobs

    def test_workflow_has_deploy_job(self, workflow):
        jobs = workflow.get("jobs", {})
        # Either deploy-dev or deploy_dev or deploy
        assert any("deploy" in j.lower() for j in jobs)

    def test_workflow_has_security_scan(self, workflow):
        jobs = workflow.get("jobs", {})
        assert any("security" in j.lower() or "scan" in j.lower() for j in jobs)

    def test_workflow_build_job_has_docker_step(self, workflow_text):
        assert "docker" in workflow_text.lower()

    def test_workflow_uses_ecr_or_registry(self, workflow_text):
        assert "ecr" in workflow_text.lower() or "registry" in workflow_text.lower()

    def test_workflow_has_helm_deploy(self, workflow_text):
        assert "helm" in workflow_text.lower()

    def test_workflow_has_kubernetes_deploy(self, workflow_text):
        assert "kubectl" in workflow_text.lower() or "kubernetes" in workflow_text.lower()

    def test_workflow_has_checkout_step(self, workflow_text):
        assert "checkout" in workflow_text.lower()

    def test_workflow_mentions_trivy(self, workflow_text):
        assert "trivy" in workflow_text.lower()

    def test_workflow_has_concurrency(self, workflow):
        assert "concurrency" in workflow

    def test_workflow_production_requires_main_branch(self, workflow_text):
        assert "main" in workflow_text


# =============================================================================
# 8. MONITORING CONFIGURATION TESTS
# =============================================================================

class TestPrometheusConfig:
    """Verify monitoring/prometheus.yml."""

    @pytest.fixture(scope="class")
    def config(self):
        return read_yaml(REPO_ROOT / "monitoring/prometheus.yml")

    @pytest.fixture(scope="class")
    def config_text(self):
        return read_file(REPO_ROOT / "monitoring/prometheus.yml")

    def test_config_is_dict(self, config):
        assert isinstance(config, dict)

    def test_config_has_global_section(self, config):
        assert "global" in config

    def test_config_has_scrape_interval(self, config):
        assert "scrape_interval" in config.get("global", {})

    def test_config_has_scrape_configs(self, config):
        assert "scrape_configs" in config
        assert len(config["scrape_configs"]) > 0

    def test_config_has_alerting_section(self, config):
        assert "alerting" in config

    def test_config_has_alertmanager_config(self, config):
        alerting = config.get("alerting", {})
        assert "alertmanagers" in alerting

    def test_config_scrapes_prometheus_self(self, config):
        jobs = [sc.get("job_name") for sc in config.get("scrape_configs", [])]
        assert "prometheus" in jobs

    def test_config_scrapes_node_exporter(self, config):
        jobs = [sc.get("job_name") for sc in config.get("scrape_configs", [])]
        assert any("node" in j.lower() for j in jobs)

    def test_config_scrapes_application(self, config):
        jobs = [sc.get("job_name") for sc in config.get("scrape_configs", [])]
        assert any("app" in j.lower() or "sanderson" in j.lower() for j in jobs)

    def test_config_has_kubernetes_scrape(self, config_text):
        assert "kubernetes" in config_text.lower()

    def test_config_has_rule_files(self, config):
        assert "rule_files" in config

    def test_config_has_external_labels(self, config):
        assert "external_labels" in config.get("global", {})


class TestGrafanaDashboard:
    """Verify monitoring/grafana-dashboard.json."""

    @pytest.fixture(scope="class")
    def dashboard(self):
        return read_json(REPO_ROOT / "monitoring/grafana-dashboard.json")

    def test_dashboard_is_dict(self, dashboard):
        assert isinstance(dashboard, dict)

    def test_dashboard_has_title(self, dashboard):
        assert "title" in dashboard
        assert "Sanderson" in dashboard["title"] or "sanderson" in dashboard["title"].lower()

    def test_dashboard_has_panels(self, dashboard):
        assert "panels" in dashboard
        assert len(dashboard["panels"]) > 0

    def test_dashboard_has_uid(self, dashboard):
        assert "uid" in dashboard

    def test_dashboard_has_templating(self, dashboard):
        assert "templating" in dashboard

    def test_dashboard_has_time_range(self, dashboard):
        assert "time" in dashboard

    def test_dashboard_has_tags(self, dashboard):
        tags = dashboard.get("tags", [])
        assert isinstance(tags, list)
        assert len(tags) > 0

    def test_dashboard_has_prometheus_datasource(self, dashboard):
        content = str(dashboard)
        assert "prometheus" in content.lower()

    def test_dashboard_has_cpu_panel(self, dashboard):
        content = str(dashboard).lower()
        assert "cpu" in content

    def test_dashboard_has_memory_panel(self, dashboard):
        content = str(dashboard).lower()
        assert "memory" in content

    def test_dashboard_has_request_rate_panel(self, dashboard):
        content = str(dashboard).lower()
        assert "request" in content or "http" in content

    def test_dashboard_schema_version(self, dashboard):
        assert "schemaVersion" in dashboard


# =============================================================================
# 9. SCRIPTS TESTS
# =============================================================================

class TestHealthCheckScript:
    """Verify scripts/health_check.py structure and functions."""

    @pytest.fixture(scope="class")
    def script(self):
        return read_file(REPO_ROOT / "scripts/health_check.py")

    def test_script_is_not_empty(self, script):
        assert len(script.strip()) > 100

    def test_script_has_main_function(self, script):
        assert "def main" in script

    def test_script_has_health_check_function(self, script):
        assert "def check" in script or "health_check" in script.lower()

    def test_script_has_argparse(self, script):
        assert "argparse" in script

    def test_script_has_env_argument(self, script):
        assert "--env" in script

    def test_script_has_logging(self, script):
        assert "logging" in script

    def test_script_checks_prometheus(self, script):
        assert "prometheus" in script.lower()

    def test_script_checks_grafana(self, script):
        assert "grafana" in script.lower()

    def test_script_checks_elasticsearch(self, script):
        assert "elasticsearch" in script.lower()

    def test_script_checks_application(self, script):
        assert "application" in script.lower() or "sanderson-app" in script.lower()

    def test_script_has_http_request(self, script):
        assert "http" in script.lower() or "request" in script.lower() or "urllib" in script.lower()

    def test_script_has_health_result_class(self, script):
        assert "HealthResult" in script

    def test_script_has_json_output(self, script):
        assert "json" in script.lower()

    def test_script_has_exit_codes(self, script):
        assert "sys.exit" in script or "return" in script

    def test_script_has_run_health_checks_function(self, script):
        assert "run_health_checks" in script

    def test_script_has_print_report_function(self, script):
        assert "print_report" in script

    def test_script_supports_text_and_json_format(self, script):
        assert "text" in script and "json" in script

    def test_script_has_environment_configs(self, script):
        assert "dev" in script and "staging" in script and "prod" in script


# =============================================================================
# 10. REQUIREMENTS.TXT TESTS
# =============================================================================

class TestRequirementsTxt:
    """Verify requirements.txt has expected packages."""

    @pytest.fixture(scope="class")
    def requirements(self):
        return read_file(REPO_ROOT / "requirements.txt")

    def test_requirements_has_pytest(self, requirements):
        assert "pytest" in requirements

    def test_requirements_has_pyyaml(self, requirements):
        assert "pyyaml" in requirements.lower() or "PyYAML" in requirements

    def test_requirements_has_boto3(self, requirements):
        assert "boto3" in requirements

    def test_requirements_has_pytest_cov(self, requirements):
        assert "pytest-cov" in requirements

    def test_requirements_has_requests(self, requirements):
        assert "requests" in requirements

    def test_requirements_not_empty(self, requirements):
        lines = [l for l in requirements.splitlines() if l.strip() and not l.strip().startswith("#")]
        assert len(lines) >= 5


# =============================================================================
# 11. INTEGRATION TESTS — module imports from health_check
# =============================================================================

class TestHealthCheckModule:
    """Import and unit-test health_check.py functions without network calls."""

    @pytest.fixture(scope="class")
    def hc(self):
        """Import health_check module by loading from path."""
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "health_check",
            str(REPO_ROOT / "scripts/health_check.py"),
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_health_result_dataclass_exists(self, hc):
        assert hasattr(hc, "HealthResult")

    def test_health_report_dataclass_exists(self, hc):
        assert hasattr(hc, "HealthReport")

    def test_health_result_has_status_field(self, hc):
        r = hc.HealthResult(service="test", status="healthy", message="ok")
        assert r.status == "healthy"

    def test_health_report_add_result(self, hc):
        report = hc.HealthReport(environment="dev", overall_status="unknown", timestamp="2024-01-01T00:00:00Z")
        r = hc.HealthResult(service="test", status="healthy", message="ok")
        report.add_result(r)
        assert len(report.checks) == 1
        assert report.summary.get("healthy") == 1

    def test_health_report_overall_healthy(self, hc):
        report = hc.HealthReport(environment="dev", overall_status="unknown", timestamp="2024-01-01T00:00:00Z")
        report.add_result(hc.HealthResult(service="s1", status="healthy", message="ok"))
        report.add_result(hc.HealthResult(service="s2", status="healthy", message="ok"))
        assert report.compute_overall_status() == "healthy"

    def test_health_report_overall_degraded(self, hc):
        report = hc.HealthReport(environment="dev", overall_status="unknown", timestamp="2024-01-01T00:00:00Z")
        report.add_result(hc.HealthResult(service="s1", status="healthy", message="ok"))
        report.add_result(hc.HealthResult(service="s2", status="degraded", message="warn"))
        assert report.compute_overall_status() == "degraded"

    def test_health_report_overall_unhealthy(self, hc):
        report = hc.HealthReport(environment="dev", overall_status="unknown", timestamp="2024-01-01T00:00:00Z")
        report.add_result(hc.HealthResult(service="s1", status="unhealthy", message="fail"))
        assert report.compute_overall_status() == "unhealthy"

    def test_health_report_to_dict(self, hc):
        report = hc.HealthReport(environment="dev", overall_status="healthy", timestamp="2024-01-01T00:00:00Z")
        report.add_result(hc.HealthResult(service="app", status="healthy", message="ok"))
        d = report.to_dict()
        assert "environment" in d
        assert "checks" in d
        assert len(d["checks"]) == 1

    def test_environment_configs_exist(self, hc):
        assert hasattr(hc, "ENVIRONMENT_CONFIGS")
        assert "dev" in hc.ENVIRONMENT_CONFIGS
        assert "staging" in hc.ENVIRONMENT_CONFIGS
        assert "prod" in hc.ENVIRONMENT_CONFIGS

    def test_run_health_checks_invalid_env_raises(self, hc):
        with pytest.raises(ValueError):
            hc.run_health_checks("nonexistent_env", skip_terraform=True)
