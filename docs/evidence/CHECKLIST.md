# CampusFlow — Evidence Capture Checklist

> **Instructions:** Each item below must be a real screenshot taken from your running system.
> Never fabricate screenshots. Mark each as ✅ once captured and stored in the correct subfolder.
> File naming suggestion: use a prefix number matching the item order (e.g., `01-python-version.png`).

---

## 01 — Environment Setup (`docs/evidence/01-environment/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | `python --version` output showing 3.11.x in PowerShell | ⬜ Pending |
| 2 | `.venv\Scripts\Activate.ps1` running and virtual env prompt active | ⬜ Pending |
| 3 | `pip list` output showing Flask, Werkzeug, Pytest etc. | ⬜ Pending |
| 4 | `git --version` and `docker --version` in PowerShell | ⬜ Pending |
| 5 | Folder tree of project root (can use VS Code Explorer sidebar) | ⬜ Pending |

---

## 02 — Application Running (`docs/evidence/02-application/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | ✅ Full dashboard with task cards and stat counters (already captured: `Dasboard.png`) | ✅ Done |
| 2 | ✅ Task creation form filled in (already captured: `task-creation.png.png`) | ✅ Done |
| 3 | ✅ Task editing page (already captured: `task editing.png`) | ✅ Done |
| 4 | ✅ Task deletion confirmation and success flash (already captured: `task-deletion.png`) | ✅ Done |
| 5 | Dashboard with filter active (e.g., Status=Overdue, showing overdue badge) | ⬜ Pending |
| 6 | `/health` endpoint response in browser (`http://127.0.0.1:5000/health`) | ⬜ Pending |
| 7 | `/metrics` endpoint response in browser (`http://127.0.0.1:5000/metrics`) | ⬜ Pending |
| 8 | Error page (404) — navigate to `/tasks/99999` | ⬜ Pending |

---

## 03 — GitHub Repository (`docs/evidence/03-github/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | GitHub repo main page (`github.com/ashu529/devops-Capstone`) showing files | ⬜ Pending |
| 2 | Commits history page showing staged commits with meaningful messages | ⬜ Pending |
| 3 | `.github/workflows/ci.yml` file viewed on GitHub | ⬜ Pending |
| 4 | `Dockerfile` viewed on GitHub | ⬜ Pending |
| 5 | `k8s/` folder structure on GitHub | ⬜ Pending |

---

## 04 — Testing (`docs/evidence/04-testing/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | ✅ Pytest output — first run of 8 tests (already captured: `01-pytest-result.png`) | ✅ Done |
| 2 | Pytest output showing all **20 tests passed** — run `pytest -v` in terminal | ⬜ Pending |

**Command to run:**
```powershell
D:\Project\CampusFlow\.venv\Scripts\pytest.exe -v
```

---

## 05 — Docker (`docs/evidence/05-docker/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | `docker build -t campusflow:latest .` output (successful build, layer by layer) | ⬜ Pending |
| 2 | `docker compose up -d --build` output | ⬜ Pending |
| 3 | ✅ Container `/health` verified (`docker-health-check.png`) | ✅ Done |
| 4 | ✅ App running in browser via Docker (`dockerized-dashboard.png`) | ✅ Done |
| 5 | `docker compose logs campusflow` showing startup log lines | ⬜ Pending |
| 6 | `docker volume ls` showing `campusflow_data` volume | ⬜ Pending |

**Commands:**
```powershell
$env:CAMPUSFLOW_SECRET_KEY = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
docker compose up -d --build
docker ps
docker compose logs campusflow
docker volume ls
```

---

## 06 — CI/CD GitHub Actions (`docs/evidence/06-cicd/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | GitHub Actions tab showing workflow runs list | ⬜ Pending |
| 2 | ✅ Green (passing) CI run — both `test` and `docker-build` jobs green (`github-action-success.png`) | ✅ Done |
| 3 | `test` job expanded showing all 20 pytest tests passing | ⬜ Pending |
| 4 | `docker-build` job expanded showing build steps and smoke-test curl output | ⬜ Pending |

> **How to trigger:** Push any commit to GitHub. The workflow runs automatically.

---

## 07 — Kubernetes (`docs/evidence/07-deployment/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | `kubectl apply -f k8s/base/` output | ⬜ Pending |
| 2 | `kubectl get pods -l app=campusflow` showing Running/Ready status | ⬜ Pending |
| 3 | `kubectl get services` showing `campusflow-service` NodePort | ⬜ Pending |
| 4 | App accessible after `kubectl port-forward service/campusflow-service 8080:80` | ⬜ Pending |
| 5 | Blue-green: `kubectl get pods --show-labels` showing both blue and green pods | ⬜ Pending |
| 6 | `/health` returning `"color": "blue"` then after patch `"color": "green"` | ⬜ Pending |

> **Prerequisite:** Enable Kubernetes in Docker Desktop (Settings → Kubernetes → Enable Kubernetes).

---

## 08 — Monitoring and Security (`docs/evidence/08-monitoring-security/`)

| # | Screenshot | Status |
|---|-----------|--------|
| 1 | ✅ `/health` endpoint JSON response (already captured: `health-check.png`) | ✅ Done |
| 2 | `/metrics` endpoint JSON response with uptime and task counts | ⬜ Pending |
| 3 | `docker compose logs -f campusflow` showing structured log lines | ⬜ Pending |
| 4 | `logs/campusflow.log` file opened showing rotating log entries | ⬜ Pending |
| 5 | Browser DevTools → Network → Response Headers showing `X-Content-Type-Options`, `X-Frame-Options` | ⬜ Pending |
| 6 | `.env.example` file open in editor (showing variables but no real secrets) | ⬜ Pending |
| 7 | `.gitignore` open showing `.env` and `instance/` excluded | ⬜ Pending |

---

## Summary

| Section | Total Items | Captured | Pending |
|---------|------------|----------|---------|
| 01 Environment | 5 | 0 | 5 |
| 02 Application | 8 | 4 | 4 |
| 03 GitHub | 5 | 0 | 5 |
| 04 Testing | 2 | 1 | 1 |
| 05 Docker | 6 | 2 | 4 |
| 06 CI/CD | 4 | 1 | 3 |
| 07 Kubernetes | 6 | 0 | 6 |
| 08 Monitoring/Security | 7 | 1 | 6 |
| **Total** | **43** | **9** | **34** |
