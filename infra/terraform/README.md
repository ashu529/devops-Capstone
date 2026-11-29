# Infrastructure Automation (Terraform + Docker)

This folder defines declarative local infrastructure for CampusFlow using the `kreuzwerker/docker` Terraform provider:

- `docker_network.campusflow_net` — Isolated bridge network
- `docker_volume.campusflow_data` — Persistent volume mounted at `/app/instance` for SQLite storage
- `docker_image.campusflow` — Image built from the root `Dockerfile`
- `docker_container.campusflow` — Container exposed on `http://127.0.0.1:5000`

> **Environment Note:** `terraform` CLI was not installed during environment verification (`terraform : NOT FOUND`). These configuration files are ready to run once Terraform (`>= 1.5.0`) and Docker Desktop are available. For environments without Terraform, use `infra/scripts/setup.ps1` and `infra/scripts/teardown.ps1`.

## Provision

```powershell
cd infra/terraform
$env:TF_VAR_secret_key = (& ..\..\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
terraform init
terraform plan
terraform apply -auto-approve
```

## Teardown

```powershell
cd infra/terraform
terraform destroy -auto-approve
```
