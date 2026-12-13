output "app_url" {
  description = "URL to access the application"
  value       = "http://localhost:${var.external_port}"
}

output "container_name" {
  description = "Name of the running container"
  value       = docker_container.app.name
}

output "image_name" {
  description = "Image used by the container"
  value       = docker_image.app.name
}

output "network_name" {
  description = "Docker network the container is attached to"
  value       = docker_network.app_network.name
}

output "volume_name" {
  description = "Volume that stores the database"
  value       = docker_volume.app_data.name
}
