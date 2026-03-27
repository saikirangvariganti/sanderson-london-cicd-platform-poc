"""
Sanderson London — CI/CD Platform POC — pytest test suite
Self-contained: no live API/cloud/subprocess calls.
Only imports: pathlib, json, yaml, re, pytest
"""

import json
import re
from pathlib import Path

import pytest
import yaml

# ---------------------------------------------------------------------------
# Repository root — resolved relative to this test file
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).parent.parent


# ===========================================================================
# HELPER FIXTURES
# ===========================================================================

@pytest.fixture(scope="session")
def repo_root():
    return REPO_ROOT


@pytest.fixture(scope="session")
def k8s_dir(repo_root):
    return repo_root / "k8s"


@pytest.fixture(scope="session")
def tf_dir(repo_root):
    return repo_root / "terraform"


@pytest.fixture(scope="session")
def helm_dir(repo_root):
    return repo_root / "helm" / "sanderson-app"


@pytest.fixture(scope="session")
def ansible_dir(repo_root):
    return repo_root / "ansible"


@pytest.fixture(scope="session")
def monitoring_dir(repo_root):
    return repo_root / "monitoring"


@pytest.fixture(scope="session")
def app_dir(repo_root):
    return repo_root / "app"


@pytest.fixture(scope="session")
def scripts_dir(repo_root):
    return repo_root / "scripts"


@pytest.fixture(scope="session")
def workflow_path(repo_root):
    return repo_root / ".github" / "workflows" / "ci-cd.yml"


def load_yaml(path: Path):
    """Load a YAML file and return the parsed object."""
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_yaml_all(path: Path):
    """Load all YAML documents from a file."""
    return list(yaml.safe_load_all(path.read_text(encoding="utf-8")))


# ===========================================================================
# TERRAFORM TESTS
# ===========================================================================

class TestTerraformStructure:

    def test_networking_module_main_exists(self, tf_dir):
        assert (tf_dir / "modules" / "networking" / "main.tf").exists()

    def test_networking_module_variables_exists(self, tf_dir):
        assert (tf_dir / "modules" / "networking" / "variables.tf").exists()

    def test_networking_module_outputs_exists(self, tf_dir):
        assert (tf_dir / "modules" / "networking" / "outputs.tf").exists()

    def test_compute_module_main_exists(self, tf_dir):
        assert (tf_dir / "modules" / "compute" / "main.tf").exists()

    def test_compute_module_variables_exists(self, tf_dir):
        assert (tf_dir / "modules" / "compute" / "variables.tf").exists()

    def test_compute_module_outputs_exists(self, tf_dir):
        assert (tf_dir / "modules" / "compute" / "outputs.tf").exists()

    def test_env_dev_main_exists(self, tf_dir):
        assert (tf_dir / "environments" / "dev" / "main.tf").exists()

    def test_env_dev_variables_exists(self, tf_dir):
        assert (tf_dir / "environments" / "dev" / "variables.tf").exists()

    def test_networking_main_has_resource_block(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "main.tf").read_text(encoding="utf-8")
        assert "resource " in content

    def test_networking_main_has_aws_vpc(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "main.tf").read_text(encoding="utf-8")
        assert "aws_vpc" in content

    def test_networking_variables_has_vpc_cidr(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "variables.tf").read_text(encoding="utf-8")
        assert "vpc_cidr" in content

    def test_networking_variables_has_project_name(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "variables.tf").read_text(encoding="utf-8")
        assert "project_name" in content

    def test_networking_outputs_has_vpc_id(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "outputs.tf").read_text(encoding="utf-8")
        assert "vpc_id" in content

    def test_networking_outputs_has_subnet_ids(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "outputs.tf").read_text(encoding="utf-8")
        assert "subnet_ids" in content

    def test_compute_main_has_aws_instance(self, tf_dir):
        content = (tf_dir / "modules" / "compute" / "main.tf").read_text(encoding="utf-8")
        assert "aws_instance" in content

    def test_compute_variables_has_instance_type(self, tf_dir):
        content = (tf_dir / "modules" / "compute" / "variables.tf").read_text(encoding="utf-8")
        assert "instance_type" in content

    def test_compute_outputs_has_app_node_ids(self, tf_dir):
        content = (tf_dir / "modules" / "compute" / "outputs.tf").read_text(encoding="utf-8")
        assert "app_node" in content

    def test_networking_main_has_security_group(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "main.tf").read_text(encoding="utf-8")
        assert "aws_security_group" in content

    def test_networking_main_has_nat_gateway(self, tf_dir):
        content = (tf_dir / "modules" / "networking" / "main.tf").read_text(encoding="utf-8")
        assert "aws_nat_gateway" in content

    def test_env_dev_references_networking_module(self, tf_dir):
        content = (tf_dir / "environments" / "dev" / "main.tf").read_text(encoding="utf-8")
        assert "networking" in content

    def test_env_dev_references_compute_module(self, tf_dir):
        content = (tf_dir / "environments" / "dev" / "main.tf").read_text(encoding="utf-8")
        assert "compute" in content

    def test_compute_main_not_empty(self, tf_dir):
        content = (tf_dir / "modules" / "compute" / "main.tf").read_text(encoding="utf-8")
        assert len(content.strip()) > 100


# ===========================================================================
# DOCKER TESTS
# ===========================================================================

class TestDocker:

    def test_dockerfile_exists(self, app_dir):
        assert (app_dir / "Dockerfile").exists()

    def test_dockerfile_has_from(self, app_dir):
        content = (app_dir / "Dockerfile").read_text(encoding="utf-8")
        assert "FROM " in content

    def test_dockerfile_has_expose(self, app_dir):
        content = (app_dir / "Dockerfile").read_text(encoding="utf-8")
        assert "EXPOSE" in content

    def test_dockerfile_expose_port_8080(self, app_dir):
        content = (app_dir / "Dockerfile").read_text(encoding="utf-8")
        assert "8080" in content

    def test_dockerfile_has_cmd_or_entrypoint(self, app_dir):
        content = (app_dir / "Dockerfile").read_text(encoding="utf-8")
        assert "CMD" in content or "ENTRYPOINT" in content

    def test_dockerfile_has_python_base(self, app_dir):
        content = (app_dir / "Dockerfile").read_text(encoding="utf-8")
        assert "python" in content.lower()

    def test_dockerfile_is_multistage(self, app_dir):
        content = (app_dir / "Dockerfile").read_text(encoding="utf-8")
        assert content.count("FROM ") >= 2

    def test_app_py_exists(self, app_dir):
        assert (app_dir / "app.py").exists()

    def test_app_requirements_exists(self, app_dir):
        assert (app_dir / "requirements.txt").exists()

    def test_app_requirements_has_flask(self, app_dir):
        content = (app_dir / "requirements.txt").read_text(encoding="utf-8")
        assert "flask" in content.lower()

    def test_app_requirements_has_prometheus(self, app_dir):
        content = (app_dir / "requirements.txt").read_text(encoding="utf-8")
        assert "prometheus" in content.lower()

    def test_docker_compose_exists(self, repo_root):
        assert (repo_root / "docker-compose.yml").exists()

    def test_docker_compose_valid_yaml(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert data is not None

    def test_docker_compose_has_services(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert "services" in data

    def test_docker_compose_has_app_service(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert "app" in data["services"]

    def test_docker_compose_has_prometheus_service(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert "prometheus" in data["services"]

    def test_docker_compose_has_grafana_service(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert "grafana" in data["services"]

    def test_docker_compose_has_elasticsearch_service(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert "elasticsearch" in data["services"]

    def test_docker_compose_has_logstash_service(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert "logstash" in data["services"]

    def test_docker_compose_has_kibana_service(self, repo_root):
        data = load_yaml(repo_root / "docker-compose.yml")
        assert "kibana" in data["services"]


# ===========================================================================
# KUBERNETES TESTS
# ===========================================================================

class TestKubernetesManifests:

    def test_namespace_yaml_exists(self, k8s_dir):
        assert (k8s_dir / "namespace.yaml").exists()

    def test_deployment_yaml_exists(self, k8s_dir):
        assert (k8s_dir / "deployment.yaml").exists()

    def test_service_yaml_exists(self, k8s_dir):
        assert (k8s_dir / "service.yaml").exists()

    def test_ingress_yaml_exists(self, k8s_dir):
        assert (k8s_dir / "ingress.yaml").exists()

    def test_hpa_yaml_exists(self, k8s_dir):
        assert (k8s_dir / "hpa.yaml").exists()

    def test_deployment_valid_yaml(self, k8s_dir):
        docs = load_yaml_all(k8s_dir / "deployment.yaml")
        assert len(docs) >= 1

    def test_deployment_has_replicas(self, k8s_dir):
        content = (k8s_dir / "deployment.yaml").read_text(encoding="utf-8")
        assert "replicas:" in content

    def test_deployment_replicas_count(self, k8s_dir):
        docs = load_yaml_all(k8s_dir / "deployment.yaml")
        deployment = next((d for d in docs if d and d.get("kind") == "Deployment"), None)
        assert deployment is not None
        assert deployment["spec"]["replicas"] >= 1

    def test_deployment_has_containers(self, k8s_dir):
        content = (k8s_dir / "deployment.yaml").read_text(encoding="utf-8")
        assert "containers:" in content

    def test_deployment_has_liveness_probe(self, k8s_dir):
        content = (k8s_dir / "deployment.yaml").read_text(encoding="utf-8")
        assert "livenessProbe:" in content

    def test_deployment_has_readiness_probe(self, k8s_dir):
        content = (k8s_dir / "deployment.yaml").read_text(encoding="utf-8")
        assert "readinessProbe:" in content

    def test_deployment_has_resource_limits(self, k8s_dir):
        content = (k8s_dir / "deployment.yaml").read_text(encoding="utf-8")
        assert "limits:" in content

    def test_deployment_has_resource_requests(self, k8s_dir):
        content = (k8s_dir / "deployment.yaml").read_text(encoding="utf-8")
        assert "requests:" in content

    def test_service_valid_yaml(self, k8s_dir):
        data = load_yaml(k8s_dir / "service.yaml")
        assert data is not None

    def test_service_has_type(self, k8s_dir):
        content = (k8s_dir / "service.yaml").read_text(encoding="utf-8")
        assert "type:" in content

    def test_service_type_is_clusterip(self, k8s_dir):
        data = load_yaml(k8s_dir / "service.yaml")
        assert data["spec"]["type"] == "ClusterIP"

    def test_ingress_valid_yaml(self, k8s_dir):
        data = load_yaml(k8s_dir / "ingress.yaml")
        assert data is not None

    def test_ingress_kind_is_ingress(self, k8s_dir):
        data = load_yaml(k8s_dir / "ingress.yaml")
        assert data["kind"] == "Ingress"

    def test_ingress_has_rules(self, k8s_dir):
        data = load_yaml(k8s_dir / "ingress.yaml")
        assert "rules" in data["spec"]

    def test_hpa_valid_yaml(self, k8s_dir):
        data = load_yaml(k8s_dir / "hpa.yaml")
        assert data is not None

    def test_hpa_kind_is_hpa(self, k8s_dir):
        data = load_yaml(k8s_dir / "hpa.yaml")
        assert data["kind"] == "HorizontalPodAutoscaler"

    def test_hpa_has_min_replicas(self, k8s_dir):
        data = load_yaml(k8s_dir / "hpa.yaml")
        assert "minReplicas" in data["spec"]

    def test_hpa_has_max_replicas(self, k8s_dir):
        data = load_yaml(k8s_dir / "hpa.yaml")
        assert "maxReplicas" in data["spec"]

    def test_hpa_max_replicas_gt_min(self, k8s_dir):
        data = load_yaml(k8s_dir / "hpa.yaml")
        assert data["spec"]["maxReplicas"] > data["spec"]["minReplicas"]

    def test_namespace_kind_is_namespace(self, k8s_dir):
        data = load_yaml(k8s_dir / "namespace.yaml")
        assert data["kind"] == "Namespace"

    def test_namespace_has_name(self, k8s_dir):
        data = load_yaml(k8s_dir / "namespace.yaml")
        assert data["metadata"]["name"] == "sanderson-london"


# ===========================================================================
# HELM CHART TESTS
# ===========================================================================

class TestHelmChart:

    def test_chart_yaml_exists(self, helm_dir):
        assert (helm_dir / "Chart.yaml").exists()

    def test_chart_yaml_valid(self, helm_dir):
        data = load_yaml(helm_dir / "Chart.yaml")
        assert data is not None

    def test_chart_yaml_has_name(self, helm_dir):
        data = load_yaml(helm_dir / "Chart.yaml")
        assert "name" in data

    def test_chart_yaml_has_version(self, helm_dir):
        data = load_yaml(helm_dir / "Chart.yaml")
        assert "version" in data

    def test_chart_yaml_has_app_version(self, helm_dir):
        data = load_yaml(helm_dir / "Chart.yaml")
        assert "appVersion" in data

    def test_chart_yaml_name_value(self, helm_dir):
        data = load_yaml(helm_dir / "Chart.yaml")
        assert data["name"] == "sanderson-app"

    def test_values_yaml_exists(self, helm_dir):
        assert (helm_dir / "values.yaml").exists()

    def test_values_yaml_valid(self, helm_dir):
        data = load_yaml(helm_dir / "values.yaml")
        assert data is not None

    def test_values_yaml_has_replica_count(self, helm_dir):
        data = load_yaml(helm_dir / "values.yaml")
        assert "replicaCount" in data

    def test_values_yaml_has_image(self, helm_dir):
        data = load_yaml(helm_dir / "values.yaml")
        assert "image" in data

    def test_values_yaml_has_service(self, helm_dir):
        data = load_yaml(helm_dir / "values.yaml")
        assert "service" in data

    def test_templates_dir_exists(self, helm_dir):
        assert (helm_dir / "templates").exists()

    def test_templates_dir_not_empty(self, helm_dir):
        templates = list((helm_dir / "templates").glob("*.yaml"))
        assert len(templates) > 0

    def test_templates_has_deployment(self, helm_dir):
        assert (helm_dir / "templates" / "deployment.yaml").exists()

    def test_templates_has_service(self, helm_dir):
        assert (helm_dir / "templates" / "service.yaml").exists()

    def test_values_has_autoscaling(self, helm_dir):
        data = load_yaml(helm_dir / "values.yaml")
        assert "autoscaling" in data

    def test_values_has_resources(self, helm_dir):
        data = load_yaml(helm_dir / "values.yaml")
        assert "resources" in data


# ===========================================================================
# ANSIBLE TESTS
# ===========================================================================

class TestAnsible:

    def test_deploy_yml_exists(self, ansible_dir):
        assert (ansible_dir / "deploy.yml").exists()

    def test_deploy_yml_valid_yaml(self, ansible_dir):
        docs = load_yaml_all(ansible_dir / "deploy.yml")
        assert len(docs) >= 1

    def test_deploy_yml_has_hosts(self, ansible_dir):
        content = (ansible_dir / "deploy.yml").read_text(encoding="utf-8")
        assert "hosts:" in content

    def test_deploy_yml_has_tasks_or_roles(self, ansible_dir):
        content = (ansible_dir / "deploy.yml").read_text(encoding="utf-8")
        assert "tasks:" in content or "roles:" in content

    def test_deploy_yml_hosts_all(self, ansible_dir):
        docs = load_yaml_all(ansible_dir / "deploy.yml")
        # safe_load_all on a YAML list gives one document that is a list of plays
        # Flatten: handle both a list-of-dicts and a list-of-[list-of-dicts]
        plays = []
        for doc in docs:
            if isinstance(doc, list):
                plays.extend(doc)
            elif isinstance(doc, dict):
                plays.append(doc)
        play = next((p for p in plays if isinstance(p, dict) and "hosts" in p), None)
        assert play is not None
        assert play["hosts"] == "all"

    def test_role_app_deploy_tasks_exists(self, ansible_dir):
        assert (ansible_dir / "roles" / "app_deploy" / "tasks" / "main.yml").exists()

    def test_role_app_deploy_defaults_exists(self, ansible_dir):
        assert (ansible_dir / "roles" / "app_deploy" / "defaults" / "main.yml").exists()

    def test_role_tasks_valid_yaml(self, ansible_dir):
        tasks_path = ansible_dir / "roles" / "app_deploy" / "tasks" / "main.yml"
        data = load_yaml_all(tasks_path)
        assert len(data) >= 1

    def test_role_tasks_has_docker(self, ansible_dir):
        content = (ansible_dir / "roles" / "app_deploy" / "tasks" / "main.yml").read_text(encoding="utf-8")
        assert "docker" in content.lower()

    def test_role_defaults_has_app_name(self, ansible_dir):
        content = (ansible_dir / "roles" / "app_deploy" / "defaults" / "main.yml").read_text(encoding="utf-8")
        assert "app_name" in content

    def test_inventory_hosts_ini_exists(self, ansible_dir):
        assert (ansible_dir / "inventory" / "hosts.ini").exists()

    def test_inventory_has_app_nodes_group(self, ansible_dir):
        content = (ansible_dir / "inventory" / "hosts.ini").read_text(encoding="utf-8")
        assert "app_nodes" in content or "app" in content


# ===========================================================================
# GITHUB ACTIONS TESTS
# ===========================================================================

class TestGitHubActions:

    def test_workflow_file_exists(self, workflow_path):
        assert workflow_path.exists()

    def test_workflow_valid_yaml(self, workflow_path):
        data = load_yaml(workflow_path)
        assert data is not None

    def test_workflow_has_on_trigger(self, workflow_path):
        data = load_yaml(workflow_path)
        # PyYAML parses 'on:' key as Python boolean True
        trigger = data.get("on", data.get(True, {}))
        assert trigger is not None and trigger != {}

    def test_workflow_has_jobs(self, workflow_path):
        data = load_yaml(workflow_path)
        assert "jobs" in data

    def test_workflow_jobs_not_empty(self, workflow_path):
        data = load_yaml(workflow_path)
        assert len(data["jobs"]) > 0

    def test_workflow_has_build_job(self, workflow_path):
        data = load_yaml(workflow_path)
        assert "build" in data["jobs"]

    def test_workflow_has_test_job(self, workflow_path):
        data = load_yaml(workflow_path)
        assert "test" in data["jobs"]

    def test_workflow_has_deploy_staging_job(self, workflow_path):
        data = load_yaml(workflow_path)
        jobs = data["jobs"]
        assert any("staging" in job_name.lower() for job_name in jobs)

    def test_workflow_has_deploy_prod_job(self, workflow_path):
        data = load_yaml(workflow_path)
        jobs = data["jobs"]
        assert any("prod" in job_name.lower() for job_name in jobs)

    def test_workflow_has_push_trigger(self, workflow_path):
        data = load_yaml(workflow_path)
        trigger = data.get("on", data.get(True, {}))
        assert "push" in trigger

    def test_workflow_has_pull_request_trigger(self, workflow_path):
        data = load_yaml(workflow_path)
        trigger = data.get("on", data.get(True, {}))
        assert "pull_request" in trigger

    def test_workflow_build_uses_ubuntu(self, workflow_path):
        data = load_yaml(workflow_path)
        build_job = data["jobs"]["build"]
        assert "ubuntu" in build_job.get("runs-on", "")

    def test_workflow_has_security_job(self, workflow_path):
        data = load_yaml(workflow_path)
        jobs = data["jobs"]
        assert any("security" in job_name.lower() for job_name in jobs)


# ===========================================================================
# MONITORING TESTS
# ===========================================================================

class TestMonitoring:

    def test_prometheus_yml_exists(self, monitoring_dir):
        assert (monitoring_dir / "prometheus" / "prometheus.yml").exists()

    def test_prometheus_yml_valid_yaml(self, monitoring_dir):
        data = load_yaml(monitoring_dir / "prometheus" / "prometheus.yml")
        assert data is not None

    def test_prometheus_has_scrape_configs(self, monitoring_dir):
        data = load_yaml(monitoring_dir / "prometheus" / "prometheus.yml")
        assert "scrape_configs" in data

    def test_prometheus_scrape_configs_not_empty(self, monitoring_dir):
        data = load_yaml(monitoring_dir / "prometheus" / "prometheus.yml")
        assert len(data["scrape_configs"]) > 0

    def test_prometheus_has_global_section(self, monitoring_dir):
        data = load_yaml(monitoring_dir / "prometheus" / "prometheus.yml")
        assert "global" in data

    def test_prometheus_global_has_scrape_interval(self, monitoring_dir):
        data = load_yaml(monitoring_dir / "prometheus" / "prometheus.yml")
        assert "scrape_interval" in data["global"]

    def test_prometheus_has_app_job(self, monitoring_dir):
        data = load_yaml(monitoring_dir / "prometheus" / "prometheus.yml")
        job_names = [job["job_name"] for job in data["scrape_configs"]]
        assert any("sanderson" in name or "app" in name for name in job_names)

    def test_grafana_dashboard_exists(self, monitoring_dir):
        assert (monitoring_dir / "grafana" / "dashboards" / "app-dashboard.json").exists()

    def test_grafana_dashboard_valid_json(self, monitoring_dir):
        path = monitoring_dir / "grafana" / "dashboards" / "app-dashboard.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data is not None

    def test_grafana_dashboard_has_panels(self, monitoring_dir):
        path = monitoring_dir / "grafana" / "dashboards" / "app-dashboard.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "panels" in data
        assert len(data["panels"]) > 0

    def test_grafana_dashboard_has_title(self, monitoring_dir):
        path = monitoring_dir / "grafana" / "dashboards" / "app-dashboard.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "title" in data
        assert len(data["title"]) > 0

    def test_grafana_dashboard_has_uid(self, monitoring_dir):
        path = monitoring_dir / "grafana" / "dashboards" / "app-dashboard.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "uid" in data

    def test_logstash_conf_exists(self, monitoring_dir):
        assert (monitoring_dir / "elk" / "logstash.conf").exists()

    def test_logstash_conf_has_input(self, monitoring_dir):
        content = (monitoring_dir / "elk" / "logstash.conf").read_text(encoding="utf-8")
        assert "input {" in content or "input{" in content

    def test_logstash_conf_has_output(self, monitoring_dir):
        content = (monitoring_dir / "elk" / "logstash.conf").read_text(encoding="utf-8")
        assert "output {" in content or "output{" in content

    def test_logstash_conf_has_elasticsearch_output(self, monitoring_dir):
        content = (monitoring_dir / "elk" / "logstash.conf").read_text(encoding="utf-8")
        assert "elasticsearch" in content

    def test_logstash_conf_has_beats_input(self, monitoring_dir):
        content = (monitoring_dir / "elk" / "logstash.conf").read_text(encoding="utf-8")
        assert "beats" in content

    def test_logstash_conf_has_filter(self, monitoring_dir):
        content = (monitoring_dir / "elk" / "logstash.conf").read_text(encoding="utf-8")
        assert "filter {" in content or "filter{" in content


# ===========================================================================
# PYTHON SCRIPT TESTS
# ===========================================================================

class TestPythonScripts:

    def test_deployment_validator_exists(self, scripts_dir):
        assert (scripts_dir / "deployment_validator.py").exists()

    def test_pipeline_monitor_exists(self, scripts_dir):
        assert (scripts_dir / "pipeline_monitor.py").exists()

    def test_deployment_validator_has_class(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "class DeploymentValidator" in content

    def test_deployment_validator_has_validate_k8s(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "validate_kubernetes_manifests" in content

    def test_deployment_validator_has_validate_helm(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "validate_helm_chart" in content

    def test_deployment_validator_has_validate_docker(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "validate_docker_config" in content

    def test_deployment_validator_has_validate_terraform(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "validate_terraform_modules" in content

    def test_deployment_validator_has_run_all(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "run_all_validations" in content

    def test_pipeline_monitor_has_class(self, scripts_dir):
        content = (scripts_dir / "pipeline_monitor.py").read_text(encoding="utf-8")
        assert "class PipelineMonitor" in content

    def test_pipeline_monitor_has_check_health(self, scripts_dir):
        content = (scripts_dir / "pipeline_monitor.py").read_text(encoding="utf-8")
        assert "check_pipeline_health" in content

    def test_pipeline_monitor_has_get_deployment_status(self, scripts_dir):
        content = (scripts_dir / "pipeline_monitor.py").read_text(encoding="utf-8")
        assert "get_deployment_status" in content

    def test_pipeline_monitor_has_validate_env_config(self, scripts_dir):
        content = (scripts_dir / "pipeline_monitor.py").read_text(encoding="utf-8")
        assert "validate_environment_config" in content

    def test_deployment_validator_no_boto3(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "import boto3" not in content
        assert "from boto3" not in content

    def test_pipeline_monitor_no_boto3(self, scripts_dir):
        content = (scripts_dir / "pipeline_monitor.py").read_text(encoding="utf-8")
        assert "import boto3" not in content

    def test_deployment_validator_imports_cleanly(self, scripts_dir):
        """Validator reads files, has no syntax errors — importable."""
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        # Check for valid Python by compiling
        try:
            compile(content, str(scripts_dir / "deployment_validator.py"), "exec")
            compiled_ok = True
        except SyntaxError:
            compiled_ok = False
        assert compiled_ok

    def test_pipeline_monitor_imports_cleanly(self, scripts_dir):
        """Monitor reads files, has no syntax errors — importable."""
        content = (scripts_dir / "pipeline_monitor.py").read_text(encoding="utf-8")
        try:
            compile(content, str(scripts_dir / "pipeline_monitor.py"), "exec")
            compiled_ok = True
        except SyntaxError:
            compiled_ok = False
        assert compiled_ok

    def test_deployment_validator_uses_repo_root(self, scripts_dir):
        content = (scripts_dir / "deployment_validator.py").read_text(encoding="utf-8")
        assert "REPO_ROOT" in content

    def test_pipeline_monitor_uses_repo_root(self, scripts_dir):
        content = (scripts_dir / "pipeline_monitor.py").read_text(encoding="utf-8")
        assert "REPO_ROOT" in content


# ===========================================================================
# README TESTS
# ===========================================================================

class TestReadme:

    @pytest.fixture(scope="class")
    def readme_content(self, repo_root):
        return (repo_root / "README.md").read_text(encoding="utf-8")

    def test_readme_exists(self, repo_root):
        assert (repo_root / "README.md").exists()

    def test_readme_has_overview_section(self, readme_content):
        assert "Overview" in readme_content or "overview" in readme_content.lower()

    def test_readme_has_architecture_section(self, readme_content):
        assert "Architecture" in readme_content or "architecture" in readme_content.lower()

    def test_readme_has_prerequisites_or_technologies(self, readme_content):
        assert (
            "Prerequisites" in readme_content
            or "prerequisites" in readme_content.lower()
            or "Technologies" in readme_content
            or "Key Technologies" in readme_content
        )

    def test_readme_has_usage_section(self, readme_content):
        assert "Usage" in readme_content or "usage" in readme_content.lower() or "Local Development" in readme_content

    def test_readme_has_github_url(self, readme_content):
        assert "https://github.com/saikirangvariganti/sanderson-london-cicd-platform-poc" in readme_content

    def test_readme_mentions_terraform(self, readme_content):
        assert "Terraform" in readme_content or "terraform" in readme_content

    def test_readme_mentions_kubernetes(self, readme_content):
        assert "Kubernetes" in readme_content or "kubernetes" in readme_content

    def test_readme_mentions_docker(self, readme_content):
        assert "Docker" in readme_content or "docker" in readme_content

    def test_readme_mentions_github_actions(self, readme_content):
        assert "GitHub Actions" in readme_content or "github actions" in readme_content.lower()

    def test_readme_mentions_prometheus(self, readme_content):
        assert "Prometheus" in readme_content or "prometheus" in readme_content

    def test_readme_not_empty(self, readme_content):
        assert len(readme_content.strip()) > 500


# ===========================================================================
# REQUIREMENTS TESTS
# ===========================================================================

class TestRequirements:

    def test_requirements_txt_exists(self, repo_root):
        assert (repo_root / "requirements.txt").exists()

    def test_requirements_has_flask(self, repo_root):
        content = (repo_root / "requirements.txt").read_text(encoding="utf-8")
        assert "flask" in content.lower()

    def test_requirements_has_pytest(self, repo_root):
        content = (repo_root / "requirements.txt").read_text(encoding="utf-8")
        assert "pytest" in content.lower()

    def test_requirements_has_pyyaml(self, repo_root):
        content = (repo_root / "requirements.txt").read_text(encoding="utf-8")
        assert "pyyaml" in content.lower() or "yaml" in content.lower()

    def test_requirements_has_prometheus_client(self, repo_root):
        content = (repo_root / "requirements.txt").read_text(encoding="utf-8")
        assert "prometheus" in content.lower()

    def test_requirements_not_empty(self, repo_root):
        content = (repo_root / "requirements.txt").read_text(encoding="utf-8")
        lines = [l for l in content.splitlines() if l.strip() and not l.startswith("#")]
        assert len(lines) >= 3


# ===========================================================================
# INTEGRATION-STYLE VALIDATOR TESTS (using DeploymentValidator class directly)
# ===========================================================================

class TestDeploymentValidatorIntegration:
    """Run DeploymentValidator against the actual repo files."""

    @pytest.fixture(scope="class")
    def validator(self, repo_root):
        import sys
        sys.path.insert(0, str(repo_root / "scripts"))
        from deployment_validator import DeploymentValidator
        return DeploymentValidator(repo_root=repo_root)

    def test_validator_runs_k8s_validation(self, validator):
        result = validator.validate_kubernetes_manifests()
        assert isinstance(result, dict)

    def test_validator_runs_helm_validation(self, validator):
        result = validator.validate_helm_chart()
        assert isinstance(result, dict)

    def test_validator_runs_docker_validation(self, validator):
        result = validator.validate_docker_config()
        assert isinstance(result, dict)

    def test_validator_runs_terraform_validation(self, validator):
        result = validator.validate_terraform_modules()
        assert isinstance(result, dict)

    def test_validator_run_all_returns_summary(self, validator):
        report = validator.run_all_validations()
        assert "summary" in report
        assert "overall_status" in report["summary"]

    def test_validator_passes_overall(self, validator):
        report = validator.run_all_validations()
        assert report["summary"]["overall_status"] == "PASS"

    def test_pipeline_monitor_check_health(self, repo_root):
        import sys
        sys.path.insert(0, str(repo_root / "scripts"))
        from pipeline_monitor import PipelineMonitor
        monitor = PipelineMonitor(repo_root=repo_root)
        health = monitor.check_pipeline_health()
        assert "checks" in health
        assert "overall_healthy" in health

    def test_pipeline_monitor_get_deployment_status(self, repo_root):
        import sys
        sys.path.insert(0, str(repo_root / "scripts"))
        from pipeline_monitor import PipelineMonitor
        monitor = PipelineMonitor(repo_root=repo_root)
        status = monitor.get_deployment_status()
        assert "environments" in status

    def test_pipeline_monitor_validate_env_config(self, repo_root):
        import sys
        sys.path.insert(0, str(repo_root / "scripts"))
        from pipeline_monitor import PipelineMonitor
        monitor = PipelineMonitor(repo_root=repo_root)
        result = monitor.validate_environment_config("dev")
        assert "checks" in result
        assert result["environment"] == "dev"
