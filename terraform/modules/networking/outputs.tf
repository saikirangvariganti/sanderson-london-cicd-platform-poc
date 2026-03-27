# =============================================================================
# Networking Module — Outputs
# =============================================================================

output "vpc_id" {
  description = "ID of the created VPC"
  value       = aws_vpc.main.id
}

output "vpc_cidr_block" {
  description = "CIDR block of the VPC"
  value       = aws_vpc.main.cidr_block
}

output "public_subnet_ids" {
  description = "List of public subnet IDs"
  value       = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  description = "List of private subnet IDs"
  value       = aws_subnet.private[*].id
}

output "data_subnet_ids" {
  description = "List of data/database subnet IDs"
  value       = aws_subnet.data[*].id
}

output "internet_gateway_id" {
  description = "ID of the Internet Gateway"
  value       = aws_internet_gateway.main.id
}

output "nat_gateway_ids" {
  description = "List of NAT Gateway IDs"
  value       = aws_nat_gateway.main[*].id
}

output "alb_security_group_id" {
  description = "Security group ID for the Application Load Balancer"
  value       = aws_security_group.alb.id
}

output "app_security_group_id" {
  description = "Security group ID for application nodes"
  value       = aws_security_group.app.id
}

output "monitoring_security_group_id" {
  description = "Security group ID for the monitoring stack"
  value       = aws_security_group.monitoring.id
}

output "database_security_group_id" {
  description = "Security group ID for the database tier"
  value       = aws_security_group.database.id
}

output "availability_zones" {
  description = "Availability zones in which resources are deployed"
  value       = var.availability_zones
}
