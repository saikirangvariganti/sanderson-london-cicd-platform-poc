# Sanderson London — CI/CD Platform POC

## Overview

This proof-of-concept demonstrates a production-grade, hybrid **CI/CD platform** designed for Sanderson London's DevOps engineering requirements. It showcases end-to-end automation across build, test, containerisation, infrastructure provisioning, and observability — spanning both cloud (AWS) and on-premises environments.

---

## Platform Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Sanderson London CI/CD Platform                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│   Developer Push ──► GitHub Actions Pipeline                         │
│                           │                                          │
│              ┌────────────┼────────────┐                            │
│              ▼            ▼            ▼                            │
│           Build        Test         Security                         │
│           (Docker)   (pytest)      (Trivy/SAST)                     │
│              │            │            │                            │
│              └────────────┴────────────┘                            │
│                           │                                          │
│                    Containerise & Push                               │
│                    (ECR / Docker Hub)                                │
│                           │                                          │
│              ┌────────────┴────────────┐                            │
│              ▼                         ▼                            │
│         AWS Cloud                 On-Prem (Ansible)                 │
│    (EKS / Terraform)           (EC2-simulated nodes)                │
│              │                         │                            │
│              └────────────┬────────────┘                            │
│                           ▼                                          │
│              Kubernetes (EKS + self-managed)                         │
│              Helm deployments, rolling updates                       │
│                           │                                          │
│                    Observability Stack                               │
│           Prometheus ──► Grafana (dashboards)                        │
│           Elasticsearch ──► Kibana (logs)                            │
│           Alertmanager ──► PagerDuty/Slack                           │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Repository Structure

```
sanderson-london-cicd-platform-poc/
├── terraform/
│   ├── modules/
│   │   ├── networking/          # VPC, subnets, security groups
│   │   └── compute/             # EC2 instances (on-prem simulation)
│   └── environments/
│       └── dev/                 # Dev environment root module
├── ansible/
│   ├── playbooks/
│   │   ├── configure_monitoring.yml   # Prometheus, Grafana, ELK setup
│   │   └── deploy_application.yml     # Application deployment
│   └── inventory/
│       └── hosts.yml            # Dynamic inventory
├── kubernetes/
│   ├── manifests/
│   │   ├── deployment.yaml      # Application deployment spec
│   │   └── service.yaml         # ClusterIP / LoadBalancer service
│   └── helm/
│       └── values.yaml          # Helm chart overrides
├── docker/
│   ├── Dockerfile               # Multi-stage application image
│   └── docker-compose.yml       # Local dev stack with monitoring
├── .github/
│   └── workflows/
│       └── ci-cd-pipeline.yml   # Full CI/CD pipeline definition
├── monitoring/
│   ├── prometheus.yml           # Scrape configs and alerting rules
│   └── grafana-dashboard.json   # Pre-built Grafana dashboard
├── scripts/
│   └── health_check.py          # Infrastructure health check script
├── tests/
│   └── test_sanderson_cicd_platform.py  # 80+ pytest tests
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## Key Technologies

| Layer | Technology |
|---|---|
| CI/CD Pipeline | GitHub Actions |
| Containerisation | Docker, Kubernetes (EKS + self-managed) |
| Infrastructure-as-Code | Terraform (AWS), Ansible (configuration) |
| Container Registry | Amazon ECR |
| Cloud Provider | AWS (VPC, EC2, EKS, ALB, Route53) |
| On-Prem Simulation | Ansible-managed EC2 nodes |
| Monitoring | Prometheus, Grafana, Alertmanager |
| Logging | Elasticsearch, Logstash, Kibana (ELK) |
| Package Management | Helm |
| Secret Management | AWS Secrets Manager / HashiCorp Vault |
| Security Scanning | Trivy (container), Checkov (IaC) |

---

## Pipeline Stages

### Stage 1 — Build
- Checkout source code
- Run linting (flake8, shellcheck)
- Build Docker image (multi-stage)

### Stage 2 — Test
- Unit tests with pytest
- Integration tests against a local Docker Compose stack
- Code coverage report (minimum 80%)

### Stage 3 — Security
- Trivy container vulnerability scan
- Checkov IaC security scan on Terraform files
- SAST analysis

### Stage 4 — Containerise
- Tag image with commit SHA and semantic version
- Push to Amazon ECR
- Sign image with Cosign (supply chain security)

### Stage 5 — Deploy to Dev
- Update Helm `values.yaml` with new image tag
- `helm upgrade --install` to EKS dev namespace
- Smoke test via health endpoint

### Stage 6 — Deploy to Production
- Manual approval gate
- Blue/green deployment via Argo Rollouts
- Automated rollback on failure

---

## Infrastructure Design

### Cloud (AWS)
- **VPC** with public/private/data subnets across 3 AZs
- **EKS cluster** (managed node groups, Spot instances for cost optimisation)
- **ALB Ingress Controller** for traffic routing
- **RDS** (Multi-AZ) for persistent storage
- **ElastiCache** for session/cache layer

### On-Premises Simulation
- EC2 instances tagged as `on-prem-node` managed entirely via Ansible
- No AWS-managed services used — emulates bare-metal/VMware environment
- Ansible handles OS hardening, package installation, service configuration

### Networking
- VPN / Direct Connect simulation between "on-prem" and cloud VPC
- Private subnets route via NAT Gateway
- Security groups follow least-privilege principles

---

## Observability

### Metrics (Prometheus + Grafana)
- Node exporter on all hosts (CPU, memory, disk, network)
- Application-level metrics via `/metrics` endpoint
- Alerting rules for SLO breaches (error rate > 1%, p99 latency > 500ms)
- Pre-built Grafana dashboard for platform overview

### Logs (ELK Stack)
- Fluentd DaemonSet ships container logs to Elasticsearch
- Index lifecycle management (ILM) — 30-day hot, 90-day warm, 365-day cold
- Kibana dashboards for application error analysis

### Alerts
- Alertmanager routes to Slack (#devops-alerts) and PagerDuty (P1/P2)
- Dead man's switch heartbeat via Prometheus `watchdog` alert

---

## Local Development

```bash
# Clone the repo
git clone https://github.com/saikirangvariganti/sanderson-london-cicd-platform-poc.git
cd sanderson-london-cicd-platform-poc

# Install Python dependencies
pip install -r requirements.txt

# Spin up local dev stack (app + monitoring)
docker compose -f docker/docker-compose.yml up -d

# Run tests
pytest tests/ -v

# Run infrastructure health check
python scripts/health_check.py --env dev
```

---

## Terraform Usage

```bash
cd terraform/environments/dev
terraform init
terraform plan -var-file="terraform.tfvars"
terraform apply -var-file="terraform.tfvars"
```

---

## Ansible Usage

```bash
# Configure monitoring stack on all nodes
ansible-playbook -i ansible/inventory/hosts.yml \
  ansible/playbooks/configure_monitoring.yml

# Deploy application
ansible-playbook -i ansible/inventory/hosts.yml \
  ansible/playbooks/deploy_application.yml \
  --extra-vars "app_version=1.2.0"
```

---

## Relevance to Sanderson London

This POC directly addresses the Sanderson London DevOps Engineer role requirements:

- **CI/CD automation** — Full GitHub Actions pipeline with build, test, security, and multi-environment deployment
- **Containerisation** — Docker multi-stage builds + Kubernetes (EKS) with Helm lifecycle management
- **Infrastructure-as-Code** — Terraform for cloud provisioning + Ansible for configuration management
- **Monitoring** — Production-grade Prometheus/Grafana metrics + ELK logging stack
- **Hybrid cloud** — AWS cloud + Ansible-managed on-prem nodes in a single unified platform
- **Security** — Trivy scanning, IaC linting, least-privilege IAM, image signing

---

## Author

Sai Kiran Goud Variganti
GitHub: [saikirangvariganti](https://github.com/saikirangvariganti/sanderson-london-cicd-platform-poc)
