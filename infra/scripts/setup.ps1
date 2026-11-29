<#
.SYNOPSIS
    Automated setup script for CampusFlow (tests + optional Docker Compose launch).
#>
param(
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Push-Location $ProjectRoot

try {
    $VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
    $VenvPytest = Join-Path $ProjectRoot ".venv\Scripts\pytest.exe"

    if (-not (Test-Path $VenvPython)) {
        throw "Virtual environment not found at $VenvPython."
    }

    if (-not $SkipTests) {
        Write-Host "==> Running Pytest suite..." -ForegroundColor Cyan
        & $VenvPytest -v
        if ($LASTEXITCODE -ne 0) {
            throw "Pytest failed. Aborting container startup."
        }
    }

    $DockerCmd = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $DockerCmd) {
        Write-Warning "Docker CLI not found. Start locally with: .\.venv\Scripts\python.exe app.py"
        return
    }

    Write-Host "==> Checking Docker daemon status..." -ForegroundColor Cyan
    docker info *> $null
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Docker daemon is not running. Start Docker Desktop, then re-run this script or run: docker compose up -d --build"
        return
    }

    if (-not $env:CAMPUSFLOW_SECRET_KEY) {
        $env:CAMPUSFLOW_SECRET_KEY = & $VenvPython -c "import secrets; print(secrets.token_hex(32))"
        Write-Host "==> Generated ephemeral CAMPUSFLOW_SECRET_KEY for this session." -ForegroundColor Yellow
    }

    Write-Host "==> Building and starting CampusFlow via Docker Compose..." -ForegroundColor Cyan
    docker compose up -d --build
    Write-Host "==> CampusFlow is starting at http://127.0.0.1:5000 (health: /health)" -ForegroundColor Green
}
finally {
    Pop-Location
}
