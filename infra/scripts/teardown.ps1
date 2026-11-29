<#
.SYNOPSIS
    Automated teardown script for CampusFlow Docker Compose resources.
#>
param(
    [switch]$RemoveVolumes
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Push-Location $ProjectRoot

try {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        Write-Warning "Docker CLI not found. Nothing to tear down."
        return
    }

    docker info *> $null
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Docker daemon is not running. Start Docker Desktop to tear down containers."
        return
    }

    if ($RemoveVolumes) {
        Write-Host "==> Stopping containers and removing persisted volumes..." -ForegroundColor Yellow
        docker compose down -v
    }
    else {
        Write-Host "==> Stopping containers (preserving SQLite volume)..." -ForegroundColor Cyan
        docker compose down
    }
}
finally {
    Pop-Location
}
