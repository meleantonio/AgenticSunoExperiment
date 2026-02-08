output "ecr_repository_url" {
  description = "ECR repository URL (without tag) for pushing images."
  value       = aws_ecr_repository.app.repository_url
}

output "alb_dns_name" {
  description = "ALB DNS name; use this URL to access the app (HTTP)."
  value       = aws_lb.main.dns_name
}

output "alb_zone_id" {
  description = "ALB Route53 zone ID (for alias records if needed)."
  value       = aws_lb.main.zone_id
}

output "ecs_cluster_name" {
  description = "ECS cluster name."
  value       = aws_ecs_cluster.main.name
}

output "ecs_service_name" {
  description = "ECS service name."
  value       = aws_ecs_service.app.name
}

output "app_url" {
  description = "Base URL to access the application (HTTP)."
  value       = "http://${aws_lb.main.dns_name}"
}
