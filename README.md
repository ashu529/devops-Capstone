# CampusFlow — Student Task Management System

A web-based student task management dashboard built as a college DevOps capstone project demonstrating a complete end-to-end software delivery lifecycle: application development, containerisation, CI/CD automation, Kubernetes orchestration, infrastructure automation, monitoring, and security.

---

## Features

- **Task CRUD**: Create, view, edit, quick-toggle status, and delete tasks.
- **Task attributes**: `title`, `description`, `deadline`, `priority` (High / Medium / Low), `status` (Pending / In Progress / Completed).
- **Dashboard metrics**: Real-time Total, Pending, Completed, and Overdue task counts.
- **Filters and search**: Status, priority, and keyword filters on the dashboard.
- **Health endpoint**: `GET /health` → JSON database connectivity status.
- **Metrics endpoint**: `GET /metrics` → task statistics, uptime, and request count.
- **Application logging**: Console + rotating file logs (`logs/campusflow.log`).
- **Security**: Cookie hardening, security headers, production secret-key enforcement, debug-disabled in production.
- **Responsive UI**: Bootstrap 5 + Bootstrap Icons, mobile-friendly.

---

## Folder Structure

```text
CampusFlow/
├── app/
│   ├── __init__.py          # App factory, logging, error handlers, security hooks
│   ├── config.py            # Configuration with environment-variable overrides
│   ├── db.py                # SQLite connection, schema, CRUD queries, stats
│   ├── routes.py            # Blueprint routes (dashboard, CRUD, /health, /metrics)
│   ├── validators.py        # Task field validation rules
│   ├── static/css/styles.css
│   └── templates/           # Jinja2 HTML templates
├── tests/
│   ├── conftest.py          # Pytest fixtures (isolated temp SQLite DB)
│   └── test_app.py          # 20 automated tests
├── docs/
│   ├── project-report.md    # Capstone project report
│   ├── architecture/        # Architecture diagrams
│   └── evidence/            # Screenshot evidence (see evidence checklist)
├── k8s/
│   ├── base/                # ConfigMap, PVC, Deployment, Service
│   └── blue-green/          # Blue and Green deployments, service, guide
├── infra/
│   ├── terraform/           # Terraform Docker provider configuration
│   └── scripts/             # setup.ps1 / teardown.ps1 automation scripts
├── .github/workflows/
│   └── ci.yml               # GitHub Actions: test → Docker build → smoke test
├── app.py                   # Application entry point
├── Dockerfile               # Production-ready multi-stage image
├── docker-compose.yml       # Docker Compose with volume persistence
├── .dockerignore
├── .env.example             # Environment variable reference (no secrets)
├── .gitignore
├── pytest.ini
└── requirements.txt
```

---

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11+ | Application runtime |
| pip | any | Dependency installation |
| Git | 2.x | Version control |
| Docker Desktop | 29.x | Containerisation & Docker Compose |
| kubectl | 1.34+ | Kubernetes (optional, local cluster required) |
| Terraform | ≥ 1.5.0 | Infrastructure automation (optional) |

---

## Installation

```powershell
git clone https://github.com/<your-username>/CampusFlow.git
cd CampusFlow
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## Local Execution

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

Open: `http://127.0.0.1:5000`

**Optional environment variables** (copy `.env.example` → `.env`):

| Variable | Default | Purpose |
|----------|---------|---------|
| `CAMPUSFLOW_SECRET_KEY` | *(ephemeral in production)* | Flask session signing key |
| `CAMPUSFLOW_ENV` | `development` | `production` disables debug |
| `CAMPUSFLOW_DB_PATH` | `instance/campusflow.db` | SQLite database path |
| `CAMPUSFLOW_LOG_DIR` | `logs` | Log file directory |
| `CAMPUSFLOW_LOG_LEVEL` | `INFO` | Python log level |
| `CAMPUSFLOW_VERSION` | `1.0.0` | Reported in /health and /metrics |
| `CAMPUSFLOW_COLOR` | `standard` | Blue-green deployment label |
| `FLASK_PORT` | `5000` | HTTP port |

---

## Testing

```powershell
.\.venv\Scripts\pytest.exe -v
```

**Result (verified):** 20 passed — covers health, metrics, security headers, full CRUD, validation, 404 handling, statistics, overdue logic, filtering, keyword search, config security settings.

---

## Docker Execution

> **Prerequisite:** Docker Desktop must be running.

**Build and start (Docker Compose):**

```powershell
# Generate a secret key (PowerShell)
$env:CAMPUSFLOW_SECRET_KEY = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
docker compose up -d --build
```

Open: `http://127.0.0.1:5000`

**Check health:**
```powershell
curl http://127.0.0.1:5000/health
```

**View container logs:**
```powershell
docker compose logs -f campusflow
```

**Stop:**
```powershell
docker compose down          # keeps SQLite volume
docker compose down -v       # also removes volume
```

**Automated setup script (runs tests first, then starts Docker Compose):**
```powershell
.\infra\scripts\setup.ps1
.\infra\scripts\teardown.ps1 -RemoveVolumes
```

---

## CI/CD Explanation

The GitHub Actions workflow (`.github/workflows/ci.yml`) runs automatically on every push to `main`/`master` and on pull requests:

1. **`test` job** — Checks out code, sets up Python 3.11, installs dependencies, runs `pytest -v`.
2. **`docker-build` job** *(runs only after all tests pass)* — Builds the Docker image using Buildx, starts a container, waits up to 15 seconds, then hits `/health` to verify the running container is healthy. No push to a registry is performed (no credentials required for the capstone).

---

## Kubernetes Instructions

> **Prerequisite:** A running Kubernetes cluster (Docker Desktop Kubernetes, minikube, or kind).

**Apply base manifests:**
```powershell
kubectl apply -f k8s/base/configmap.yaml
kubectl apply -f k8s/base/pvc.yaml
kubectl apply -f k8s/base/deployment.yaml
kubectl apply -f k8s/base/service.yaml
kubectl get pods -l app=campusflow
kubectl port-forward service/campusflow-service 8080:80
```
Open: `http://127.0.0.1:8080`

**Blue-Green deployment:**
See [`k8s/blue-green/README.md`](k8s/blue-green/README.md) for step-by-step instructions including traffic switching and instant rollback.

---

## Infrastructure Automation (Terraform)

> **Prerequisite:** Terraform ≥ 1.5.0 and Docker Desktop running.

```powershell
cd infra/terraform
$env:TF_VAR_secret_key = & ..\..\  .venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
terraform init
terraform apply -auto-approve
terraform destroy -auto-approve  # teardown
```

See [`infra/terraform/README.md`](infra/terraform/README.md) for details.

---

## Security Practices

- **Never commit secrets.** Use `.env` (git-ignored) or environment variables.
- **Generate a strong key:** `python -c "import secrets; print(secrets.token_hex(32))"`
- **Debug mode is locked off** when `CAMPUSFLOW_ENV=production`.
- **HTTP security headers** (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`) are added to every response.
- **Session cookies** use `HttpOnly` and `SameSite=Lax` settings.
- **Request size** is capped at 1 MiB via `MAX_CONTENT_LENGTH`.
- The container runs as **non-root user `appuser` (UID 10001)**.

---

## Endpoints Reference

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Task dashboard |
| POST | `/tasks` | Create task |
| GET | `/tasks/<id>` | Task detail |
| GET, POST | `/tasks/<id>/edit` | Edit task |
| POST | `/tasks/<id>/status` | Quick status update |
| POST | `/tasks/<id>/delete` | Delete task |
| GET | `/health` | Health check (JSON) |
| GET | `/metrics` | Operational metrics (JSON) |
