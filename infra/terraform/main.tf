terraform {
  required_version = ">= 1.5.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "campusflow_net" {
  name = "${var.app_name}-network"
}

resource "docker_volume" "campusflow_data" {
  name = "${var.app_name}-sqlite-data"
}

resource "docker_image" "campusflow" {
  name = "${var.app_name}:${var.app_version}"
  build {
    context    = abspath("${path.module}/../..")
    dockerfile = "Dockerfile"
  }
}

resource "docker_container" "campusflow" {
  name  = "${var.app_name}-tf"
  image = docker_image.campusflow.image_id

  restart = "unless-stopped"

  ports {
    internal = 5000
    external = var.host_port
  }

  env = [
    "FLASK_HOST=0.0.0.0",
    "FLASK_PORT=5000",
    "FLASK_DEBUG=false",
    "CAMPUSFLOW_ENV=production",
    "CAMPUSFLOW_VERSION=${var.app_version}",
    "CAMPUSFLOW_DB_PATH=/app/instance/campusflow.db",
    "CAMPUSFLOW_LOG_DIR=/app/logs",
    "CAMPUSFLOW_LOG_LEVEL=INFO",
    "CAMPUSFLOW_SECRET_KEY=${var.secret_key}"
  ]

  volumes {
    volume_name    = docker_volume.campusflow_data.name
    container_path = "/app/instance"
  }

  networks_advanced {
    name = docker_network.campusflow_net.name
  }
}
