output "container_name" {
  description = "Name of the provisioned CampusFlow Docker container."
  value       = docker_container.campusflow.name
}

output "application_url" {
  description = "Local URL where CampusFlow is reachable."
  value       = "http://127.0.0.1:${var.host_port}"
}

output "health_check_url" {
  description = "Health endpoint URL."
  value       = "http://127.0.0.1:${var.host_port}/health"
}

output "data_volume_name" {
  description = "Docker volume storing SQLite data."
  value       = docker_volume.campusflow_data.name
}
