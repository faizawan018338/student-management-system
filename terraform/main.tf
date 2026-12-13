terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# Local Docker provider (no paid cloud needed)
provider "docker" {}

# Resource 1: private network for the app
resource "docker_network" "app_network" {
  name = var.network_name
}

# Resource 2: persistent volume for the SQLite database
resource "docker_volume" "app_data" {
  name = var.volume_name
}

# Resource 3: Docker image built from the project's Dockerfile
resource "docker_image" "app" {
  name = var.image_name

  build {
    context = "${path.module}/.."
    tag     = [var.image_name]
  }
}

# Resource 4: container running the Student Management System
resource "docker_container" "app" {
  name    = var.container_name
  image   = docker_image.app.image_id
  restart = "unless-stopped"

  ports {
    internal = 5000
    external = var.external_port
  }

  env = [
    "APP_VERSION=${var.app_version}",
    "DATABASE_PATH=/data/students.db",
  ]

  volumes {
    volume_name    = docker_volume.app_data.name
    container_path = "/data"
  }

  networks_advanced {
    name = docker_network.app_network.name
  }
}
