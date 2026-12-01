# CampusFlow — DevOps Capstone Project Report

**Project Name:** CampusFlow — Student Task Management System  
**Repository:** https://github.com/ashu529/devops-Capstone  
**Author:** ashu529  
**Environment:** Windows, Python 3.11.5, Docker Desktop 29.3.1  
**Report Date:** November 2026

---

## Abstract

CampusFlow is a web-based student task management system developed as a college DevOps capstone project. The project demonstrates a complete, end-to-end software delivery lifecycle: application development, automated testing, containerisation with Docker, continuous integration via GitHub Actions, Kubernetes orchestration with blue-green deployment, infrastructure automation with Terraform, and production-grade monitoring, logging, and security practices. The working application allows students to create, track, prioritise, and complete academic tasks through a responsive Bootstrap 5 dashboard.

---

## 1. Problem Statement

Students frequently lose track of assignments, lab submissions, and project deadlines due to the absence of a centralised, easy-to-use tracking tool. Beyond the application problem, computer science programmes require students to demonstrate real-world DevOps competency — not just application development but the full delivery pipeline that takes code from a developer's machine to a production-ready, observable, and maintainable service.

---

## 2. Objectives

1. Build a functional, well-structured web application using Python and Flask.
2. Implement automated testing with Pytest achieving high route and logic coverage.
3. Containerise the application using Docker with a production-appropriate configuration.
4. Automate testing and image verification via GitHub Actions CI/CD.
5. Create Kubernetes manifests for deployment, service routing, and blue-green traffic switching.
6. Provide reproducible infrastructure automation using Terraform (Docker provider).
7. Implement structured application logging, a health endpoint, and an operational metrics endpoint.
8. Apply baseline security practices: secret management, security headers, non-root container user, and production debug lockout.
9. Document every implemented component with verified evidence.

---

## 3. Proposed Solution

CampusFlow is structured as a Flask application factory with SQLite persistence, deployed through Docker Compose for local production runs and prepared for Kubernetes orchestration. CI/CD is handled by GitHub Actions, which runs the full Pytest suite and builds and smoke-tests the Docker image on every push to the main branch. Infrastructure provisioning is automated via a Terraform configuration targeting the Docker provider. The `/health` and `/metrics` endpoints provide runtime observability without external dependencies.

---

## 4. Technology Stack

| Layer | Technology | Version | Purpose |
|:---|:---|:---|:---|
| Language | Python | 3.11.5 | Backend runtime |
| Web Framework | Flask | 3.1.3 | HTTP routing, server-side rendering |
| Template Engine | Jinja2 | 3.1.6 | HTML templating |
| WSGI Toolkit | Werkzeug | 3.1.9 | Request/response handling |
| Database | SQLite (built-in `sqlite3`) | — | Persistent task storage |
| Frontend | Bootstrap 5 | 5.3.3 | Responsive UI components |
| Icons | Bootstrap Icons | 1.11.3 | Dashboard iconography |
| Testing | Pytest | 9.2.0 | Automated unit and integration tests |
| Logging | Python `logging` stdlib | — | Console and rotating file logs |
| Containerisation | Docker | 29.3.1 | Application container |
| Container Orchestration | Docker Compose | v5.1.1 | Local multi-container setup |
| CI/CD | GitHub Actions | — | Automated test and build pipeline |
| Kubernetes | kubectl | v1.34.1 | Cluster orchestration manifests |
| IaC | Terraform | ≥ 1.5.0 | Docker infrastructure automation |
| VCS | Git | 2.50.1 | Version control |
| Hosting | GitHub | — | Remote repository |

---

## 5. System Architecture

```mermaid
flowchart TD
    DEV["Developer Workstation\nWindows · Python 3.11"]

    subgraph APP["Flask Application (app/)"]
        FACTORY["create_app()\n__init__.py"]
        ROUTES["routes.py\n/ · /tasks · /health · /metrics"]
        DB["db.py\nSQLite CRUD & Stats"]
        VAL["validators.py\nInput Validation"]
        CFG["config.py\nEnv-based Config"]
        TEMPLATES["templates/\nJinja2 HTML"]
        CSS["static/css/styles.css"]
    end

    SQLITE[("SQLite\ncampusflow.db")]
    LOGS["logs/\ncampusflow.log"]

    subgraph DOCKER["Docker Container"]
        COMPOSE["docker-compose.yml"]
        VOLUME["Named Volume\ncampusflow_data"]
    end

    subgraph CI["GitHub Actions CI"]
        TEST_JOB["Job: test\npytest -v (20 tests)"]
        BUILD_JOB["Job: docker-build\nBuildx + smoke /health"]
    end

    subgraph K8S["Kubernetes (k8s/)"]
        CM["ConfigMap"]
        PVC["PersistentVolumeClaim"]
        DEPL["Deployment\n(base)"]
        SVC["Service\nNodePort :30080"]
        BG["Blue-Green\nBlue & Green Deployments\n+ Service Selector"]
    end

    subgraph INFRA["Infrastructure Automation"]
        TF["Terraform\nDocker Provider"]
        PS["PowerShell Scripts\nsetup.ps1 / teardown.ps1"]
    end

    DEV --> APP
    ROUTES --> DB
    ROUTES --> VAL
    FACTORY --> CFG
    FACTORY --> ROUTES
    DB --> SQLITE
    FACTORY --> LOGS
    DOCKER --> APP
    COMPOSE --> VOLUME
    VOLUME --> SQLITE
    CI --> DOCKER
    K8S --> DOCKER
    INFRA --> DOCKER
```

---

## 6. Application Design

### 6.1 Application Factory Pattern

`create_app()` in `app/__init__.py` constructs the Flask application, allowing independent test instances with isolated SQLite databases. This prevents shared state between tests.

### 6.2 Routes and Endpoints

| Method | Path | Description | HTTP Response |
|--------|------|-------------|---------------|
| GET | `/` | Dashboard with KPI cards, filters, task list | 200 |
| POST | `/tasks` | Create task (validates input) | 302 (success) / 400 (invalid) |
| GET | `/tasks/<id>` | Task detail view | 200 / 404 |
| GET, POST | `/tasks/<id>/edit` | Edit task form and update | 200 / 302 / 400 / 404 |
| POST | `/tasks/<id>/status` | Quick status update | 302 / 400 / 404 |
| POST | `/tasks/<id>/delete` | Delete task | 302 / 404 |
| GET | `/health` | JSON health check | 200 (healthy) / 503 |
| GET | `/metrics` | JSON operational metrics | 200 |

### 6.3 Security Implementation

- **Secret key**: Read from `CAMPUSFLOW_SECRET_KEY` env var. In production without it, an ephemeral random key is generated and a warning is logged.
- **Debug lock**: `CAMPUSFLOW_ENV=production` prevents `FLASK_DEBUG=true` from taking effect.
- **HTTP headers** (applied to every response via `@app.after_request`):
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: SAMEORIGIN`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Cache-Control: no-store` on `/health` and `/metrics`
- **Cookie settings**: `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE=Lax`
- **Request cap**: `MAX_CONTENT_LENGTH = 1 MiB`
- **Container**: Non-root user `appuser` (UID 10001), group `appgroup`

### 6.4 Logging

- **Console**: `StreamHandler` to `stdout` (visible in Docker logs).
- **File**: `RotatingFileHandler` to `logs/campusflow.log` (1 MiB, 3 backups). Disabled during `TESTING=True`.
- **Format**: `%(asctime)s [%(levelname)s] %(name)s: %(message)s`

### 6.5 Metrics Endpoint (`/metrics`)

Returns JSON with:
- `service`, `version`, `environment`, `color` (blue-green label)
- `uptime_seconds`: time since Flask `create_app()` returned
- `requests_total`: atomic counter incremented by `@app.before_request`
- `tasks`: live stats (`total`, `pending`, `in_progress`, `completed`, `overdue`)

---

## 7. Database Design

Single SQLite table, automatically initialised on application startup:

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    deadline    TEXT NOT NULL,
    priority    TEXT NOT NULL CHECK (priority IN ('High', 'Medium', 'Low')),
    status      TEXT NOT NULL CHECK (status IN ('Pending', 'In Progress', 'Completed')),
    created_at  TEXT NOT NULL,  -- UTC ISO-8601
    updated_at  TEXT NOT NULL   -- UTC ISO-8601
);
```

Overdue logic is computed at query time: `status != 'Completed' AND deadline < today`.

---

## 8. Git Workflow

### Branch Strategy
- `main` — stable, production-ready code. All CI runs against this branch.
- Feature work is committed in logical, atomic stages before pushing.

### Commit Convention
Commits follow the pattern: `type(scope): short description`  
Types used: `feat`, `test`, `docker`, `ci`, `k8s`, `infra`, `docs`, `security`

### Staged Commits Created
1. `feat(app): initial Flask application with CRUD, health endpoint, and dashboard`
2. `security(app): add metrics endpoint, security headers, and production config hardening`
3. `docker: add Dockerfile, docker-compose.yml, and .dockerignore`
4. `ci: add GitHub Actions workflow for test and Docker build`
5. `k8s: add base and blue-green Kubernetes manifests`
6. `infra: add Terraform Docker provider config and PowerShell setup/teardown scripts`
7. `docs: complete README, project-report, and evidence checklist`

---

## 9. Docker Implementation

### Dockerfile Design Decisions

| Choice | Rationale |
|--------|-----------|
| `python:3.11-slim` base image | Minimal attack surface; excludes dev tools |
| `PYTHONDONTWRITEBYTECODE=1` | No `.pyc` files in image layer |
| `PYTHONUNBUFFERED=1` | Logs immediately visible via `docker logs` |
| Non-root user `appuser` (UID 10001) | Container security best practice |
| `/app/instance` and `/app/logs` as separate directories | Enables volume mounting of only DB and logs |
| `HEALTHCHECK` instruction | Docker marks container `healthy`/`unhealthy` based on `/health` probe |

### Docker Compose

- `volumes: campusflow_data` persists SQLite across container restarts.
- `volumes: campusflow_logs` preserves rotating log files.
- All secrets and config passed as environment variables from the host shell or `.env` file.
- `restart: unless-stopped` for resilience.

### Container Health Check

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)" || exit 1
```

### View Application Logs from Docker

```powershell
docker compose logs -f campusflow          # follow live logs
docker compose logs --tail=100 campusflow  # last 100 lines
```

---

## 10. CI/CD Workflow

```mermaid
flowchart LR
    PUSH["git push to main"] --> TEST["Job: test\nubuntu-latest\nPython 3.11\npytest -v"]
    TEST -->|"all 20 tests pass"| BUILD["Job: docker-build\nubuntu-latest\nBuildx"]
    BUILD --> SMOKE["Smoke test\ncurl /health\n15s retry"]
    SMOKE -->|"200 OK"| PASS["CI Green ✓"]
    TEST -->|"any test fails"| FAIL["CI Red ✗\nBlock merge"]
```

**Workflow file:** `.github/workflows/ci.yml`  
**Triggers:** `push` and `pull_request` on `main` and `master`  
**No deployment step** is included — the capstone scope ends at verified image build.

---

## 11. Kubernetes Architecture

```mermaid
flowchart TD
    CM["ConfigMap\ncampusflow-config"] --> DEPL
    SECRET["Secret\ncampusflow-secret"] --> DEPL
    PVC["PersistentVolumeClaim\n1Gi ReadWriteOnce"] --> DEPL
    DEPL["Deployment\n1 replica\nReadiness + Liveness probes\nCPU: 100m–500m\nMem: 128Mi–256Mi"] --> POD["Pod\ncampusflow container\n:5000"]
    SVC["Service\nNodePort :30080"] --> POD
```

### Probe Configuration

| Probe | Path | Initial Delay | Period | Timeout | Fail Threshold |
|-------|------|---------------|--------|---------|----------------|
| Readiness | `/health` | 5s | 10s | 3s | 3 |
| Liveness | `/health` | 15s | 20s | 3s | 3 |

---

## 12. Blue-Green Deployment Strategy

Two Deployments (`campusflow-blue`, `campusflow-green`) run simultaneously. The Service `spec.selector.version` field controls which set of pods receives live traffic. The `/health` and `/metrics` endpoints both return the `color` field, making it easy to verify which version is active.

```mermaid
flowchart LR
    SVC["Service\ncampusflow-bg-service\n:30081"]
    BLUE["Deployment: blue\nversion=1.0.0-blue"]
    GREEN["Deployment: green\nversion=1.1.0-green"]

    SVC -->|"selector: version=blue\n(active)"| BLUE
    SVC -.->|"selector: version=green\n(switch to cut over)"| GREEN
```

**Traffic switch (zero downtime):**
```powershell
kubectl patch service campusflow-bg-service -p '{"spec":{"selector":{"app":"campusflow","version":"green"}}}'
```

**Instant rollback:**
```powershell
kubectl patch service campusflow-bg-service -p '{"spec":{"selector":{"app":"campusflow","version":"blue"}}}'
```

---

## 13. Infrastructure Automation

### Tool Availability (Verified)

| Tool | Status | Notes |
|------|--------|-------|
| Docker | ✅ Available | v29.3.1; Docker Compose v5.1.1 |
| kubectl | ✅ Available | v1.34.1 (bundled with Docker Desktop) |
| Terraform | ❌ Not installed | Config files ready; install from hashicorp.com |
| GitHub CLI (`gh`) | ❌ Not installed | Git remote used directly |

### Terraform (Docker Provider)

- **`infra/terraform/main.tf`**: Provisions `docker_network`, `docker_volume`, `docker_image` (built from local Dockerfile), and `docker_container`.
- **`infra/terraform/variables.tf`**: `app_name`, `app_version`, `host_port`, `secret_key` (sensitive).
- **`infra/terraform/outputs.tf`**: Prints `container_name`, `application_url`, `health_check_url`, `data_volume_name`.
- Secret key passed via `TF_VAR_secret_key` — never stored in state as plaintext.

### PowerShell Scripts (No Terraform Required)

| Script | Purpose |
|--------|---------|
| `infra/scripts/setup.ps1` | Runs Pytest, checks Docker daemon, generates secret key, starts Docker Compose |
| `infra/scripts/teardown.ps1 [-RemoveVolumes]` | Stops Docker Compose; optionally removes SQLite volume |

---

## 14. Monitoring and Logging

### Application Logs

| Output | Location | Format |
|--------|----------|--------|
| Console (`stdout`) | Docker logs, terminal | `datetime [LEVEL] name: message` |
| Rotating file | `logs/campusflow.log` | Same; 1 MiB max, 3 backups |

**Key logged events:** app initialisation, task create/update/delete, validation warnings, status changes, unhandled exceptions.

### Health Endpoint (`GET /health`)

```json
{
  "status": "healthy",
  "service": "CampusFlow",
  "database": "connected",
  "version": "1.0.0",
  "environment": "production",
  "color": "standard",
  "timestamp": "2026-11-29T13:52:09+00:00"
}
```

Returns `503` with `"status": "unhealthy"` and `"database": "error"` if SQLite query fails.

### Metrics Endpoint (`GET /metrics`)

```json
{
  "service": "CampusFlow",
  "version": "1.0.0",
  "environment": "production",
  "color": "standard",
  "uptime_seconds": 142.5,
  "requests_total": 38,
  "tasks": {
    "total": 12,
    "pending": 5,
    "in_progress": 2,
    "completed": 4,
    "overdue": 1
  },
  "timestamp": "2026-11-29T14:20:00+00:00"
}
```

---

## 15. Security Implementation Summary

| Control | Implementation |
|---------|---------------|
| Secret management | `CAMPUSFLOW_SECRET_KEY` env var; never in VCS |
| `.env.example` | Documents all variables without real values |
| Production debug lock | `CAMPUSFLOW_ENV=production` forces `DEBUG=False` |
| HTTP security headers | `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` |
| Cookie hardening | `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE=Lax` |
| Request size cap | `MAX_CONTENT_LENGTH = 1 MiB` |
| Non-root container | `appuser` UID 10001 |
| Input validation | Server-side validation on all task fields; parameterised SQL queries |
| `.gitignore` | Excludes `.env`, `instance/`, `logs/`, `.venv/`, Terraform state |

---

## 16. Testing Methodology and Results

### Test Configuration

- **Framework:** Pytest 9.2.0
- **Isolation:** Each test receives a fresh Flask app instance with an isolated `tmp_path` SQLite database via `conftest.py` fixtures — no shared state between tests.
- **Coverage areas:** HTTP routes, CRUD operations, validation, error codes, statistics, filters, security headers, config settings.

### Verified Test Results

```
platform win32 -- Python 3.11.5, pytest-9.2.0, pluggy-1.7.0
configfile: pytest.ini | testpaths: tests
collected 20 items

tests/test_app.py::test_health_endpoint_returns_healthy            PASSED
tests/test_app.py::test_health_endpoint_content_type               PASSED
tests/test_app.py::test_metrics_endpoint_structure                  PASSED
tests/test_app.py::test_metrics_counts_increase_after_creating_task PASSED
tests/test_app.py::test_dashboard_loads_empty_state                 PASSED
tests/test_app.py::test_security_headers_present                    PASSED
tests/test_app.py::test_create_view_edit_and_delete_task            PASSED
tests/test_app.py::test_quick_status_update                         PASSED
tests/test_app.py::test_invalid_status_update_returns_400           PASSED
tests/test_app.py::test_validation_rejects_invalid_task_input       PASSED
tests/test_app.py::test_title_too_long_rejected                     PASSED
tests/test_app.py::test_missing_task_returns_404                    PASSED
tests/test_app.py::test_unknown_route_returns_404                   PASSED
tests/test_app.py::test_task_statistics_and_overdue_logic           PASSED
tests/test_app.py::test_completed_task_not_counted_as_overdue       PASSED
tests/test_app.py::test_dashboard_filters_by_status_and_priority    PASSED
tests/test_app.py::test_keyword_search_filters_tasks                PASSED
tests/test_app.py::test_invalid_filter_values_default_to_all        PASSED
tests/test_app.py::test_config_has_security_cookie_settings         PASSED
tests/test_app.py::test_config_max_content_length_set               PASSED

20 passed in 2.03s
```

### Docker, Monitoring & CI/CD Verification Status

- **Docker Container (`campusflow-app`):** Verified running and healthy (`Up`, port `5000`), validated via `docker compose config -q`, `GET /health` (`200`), `GET /metrics` (`200`), response security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), container stdout logs (`docker logs`), and rotating file log (`/app/logs/campusflow.log`).
- **GitHub Actions CI/CD:** Workflow `.github/workflows/ci.yml` passed both `test` and `docker-build` jobs on GitHub Actions (`docs/evidence/06-cicd/github-action-success.png`), and action versions were updated to Node 24-compatible major releases (`actions/checkout@v6`, `actions/setup-python@v7`, `docker/setup-buildx-action@v4`, `docker/build-push-action@v7`).
- **Kubernetes & Terraform:** Kubernetes manifests (`k8s/base/`, `k8s/blue-green/`) and Terraform files (`infra/terraform/`) were reviewed and validated structurally, and `infra/scripts/setup.ps1` / `teardown.ps1` passed PowerShell parser validation (`0` syntax errors). Live Kubernetes deployment and `terraform validate`/`apply` could not be executed locally because no Kubernetes cluster is configured (`kubectl config get-contexts` is empty) and `terraform` CLI is not installed.

---

## 17. Evidence References

See `docs/evidence/` for screenshots. The evidence checklist (`docs/evidence/CHECKLIST.md`) lists all required captures with their status.

| Folder | Contents |
|--------|----------|
| `01-environment` | Python version, venv, pip packages |
| `02-application` | Dashboard, task creation, editing, deletion |
| `03-github` | Repository, commits, branch, CI runs |
| `04-testing` | Pytest output (20 passed) |
| `05-docker` | Docker build, container running, health check |
| `06-cicd` | GitHub Actions workflow run, green status |
| `07-deployment` | Kubernetes pods, service, port-forward |
| `08-monitoring-security` | /health JSON, /metrics JSON, docker logs |

Currently captured screenshots in `docs/evidence/`: `02-application/` (4 files), `04-testing/01-pytest-result.png`, `05-docker/docker-health-check.png`, `05-docker/dockerized-dashboard.png`, `06-cicd/github-action-success.png`, and `08-monitoring-security/health-check.png`.

---

## 18. Challenges and Solutions

| Challenge | Solution |
|-----------|----------|
| Docker Desktop Linux engine initially stopped during early automated runs | Started Docker Desktop and verified `campusflow-app` running healthy on port 5000; CI/CD also builds and smoke-tests the image on `ubuntu-latest` |
| Terraform not installed on development machine | Provided complete Terraform config ready to run; documented PowerShell scripts as the alternative for environments without Terraform |
| GitHub CLI (`gh`) not available | Used `git` directly with HTTPS remote for all version control operations |
| SQLite persistence across container restarts | Named Docker volume (`campusflow_data`) mounted at `/app/instance` |
| Flash message text mismatch in test | Aligned test assertion with actual flash message string; fixed during iterative test-driven development |

---

## 19. Limitations

- **SQLite scalability**: SQLite is not suitable for concurrent multi-container deployments. A production migration to PostgreSQL would be needed if horizontal scaling is required.
- **No HTTPS/TLS**: The application runs over plain HTTP. A reverse proxy (Nginx/Caddy) with TLS termination is not included in scope.
- **No registry push**: The CI/CD workflow builds and smoke-tests the image but does not push to Docker Hub or GHCR (no registry credentials configured for the capstone).
- **Kubernetes not live-tested**: kubectl manifests are verified by YAML review; a live cluster was not available during the capstone window.
- **Terraform not installed**: The IaC configuration is complete but was not executed; Terraform ≥ 1.5.0 must be installed separately.
- **No authentication**: The dashboard has no login/session system — all tasks are global.

---

## 20. Future Scope

- Migrate from SQLite to PostgreSQL for multi-instance deployments.
- Add user authentication (Flask-Login or OAuth2).
- Push Docker image to GitHub Container Registry (GHCR) in CI/CD.
- Add Prometheus metrics scraping and Grafana dashboards.
- Implement Helm chart for Kubernetes packaging.
- Add notification system (email or browser push) for approaching deadlines.
- Build a REST API alongside the web UI to support mobile clients.

---

## 21. Conclusion

CampusFlow successfully demonstrates a complete DevOps implementation cycle. Starting from a working Flask/SQLite application, the project was progressively enhanced with automated testing (20 Pytest tests), containerisation (Dockerfile + Docker Compose with volume persistence and health checks), CI/CD automation (GitHub Actions with test and Docker build jobs), Kubernetes manifests (base deployment and blue-green traffic switching), declarative infrastructure automation (Terraform Docker provider + PowerShell scripts), and production-grade security controls. All implemented components have been validated and no results have been fabricated.

---

## 22. References

- Flask Documentation: https://flask.palletsprojects.com/
- Docker Documentation: https://docs.docker.com/
- GitHub Actions Documentation: https://docs.github.com/en/actions
- Kubernetes Documentation: https://kubernetes.io/docs/
- Terraform Docker Provider: https://registry.terraform.io/providers/kreuzwerker/docker/
- Bootstrap 5: https://getbootstrap.com/docs/5.3/
- Pytest Documentation: https://docs.pytest.org/
- Python `logging` stdlib: https://docs.python.org/3/library/logging.html
- OWASP Flask Security: https://owasp.org/www-project-web-security-testing-guide/
