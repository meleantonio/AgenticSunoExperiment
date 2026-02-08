# AWS deployment variables.
# Copy terraform.tfvars.example to terraform.tfvars and set values.

variable "aws_region" {
  description = "AWS region for all resources."
  type        = string
  default     = "us-east-1"
}

variable "app_name" {
  description = "Application name (used in resource names)."
  type        = string
  default     = "frontier-conjecture"
}

variable "environment" {
  description = "Environment label (e.g. staging, production)."
  type        = string
  default     = "staging"
}

variable "ecr_repository_name" {
  description = "ECR repository name for the app image."
  type        = string
  default     = "frontier-conjecture"
}

variable "app_image_tag" {
  description = "Docker image tag to deploy (e.g. latest or git SHA)."
  type        = string
  default     = "latest"
}

variable "cpu" {
  description = "Fargate task CPU units (256, 512, 1024, 2048, 4096)."
  type        = number
  default     = 512
}

variable "memory_mb" {
  description = "Fargate task memory in MB (512–4096 in steps)."
  type        = number
  default     = 1024
}

variable "desired_count" {
  description = "Number of ECS tasks to run."
  type        = number
  default     = 1
}

variable "enable_ecr_lifecycle" {
  description = "Keep only last N images in ECR to save cost."
  type        = bool
  default     = true
}

variable "ecr_keep_count" {
  description = "Number of images to retain when lifecycle is enabled."
  type        = number
  default     = 10
}
