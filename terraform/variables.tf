variable "image_name" {
  description = "Name:tag of the Docker image to build"
  type        = string
  default     = "student-app-tf:1.0"
}

variable "container_name" {
  description = "Name of the application container"
  type        = string
  default     = "student-app-tf"
}

variable "external_port" {
  description = "Host port mapped to the container's port 5000"
  type        = number
  default     = 5001
}

variable "app_version" {
  description = "Application version shown in the UI"
  type        = string
  default     = "1.0"
}

variable "network_name" {
  description = "Docker network name"
  type        = string
  default     = "student-network"
}

variable "volume_name" {
  description = "Docker volume name for database storage"
  type        = string
  default     = "student-data-tf"
}
