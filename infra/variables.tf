variable "project" {
  description = "Project name, used as a prefix for resource names"
  type        = string
  default     = "gpon-telemetry"
}

variable "environment" {
  description = "Deployment environment (dev, prod)"
  type        = string
  default     = "dev"
}

variable "location" {
  description = "Azure region for all resources"
  type        = string
  default     = "swedencentral"
}