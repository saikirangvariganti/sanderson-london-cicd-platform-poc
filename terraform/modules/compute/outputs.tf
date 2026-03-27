# =============================================================================
# Compute Module — Outputs
# =============================================================================

output "app_node_ids" {
  description = "List of EC2 instance IDs for application nodes"
  value       = aws_instance.app_node[*].id
}

output "app_node_private_ips" {
  description = "Private IP addresses of application nodes"
  value       = aws_instance.app_node[*].private_ip
}

output "monitoring_node_id" {
  description = "EC2 instance ID for the monitoring node"
  value       = aws_instance.monitoring_node.id
}

output "monitoring_node_private_ip" {
  description = "Private IP address of the monitoring node"
  value       = aws_instance.monitoring_node.private_ip
}

output "bastion_public_ip" {
  description = "Public IP of the bastion host (if enabled)"
  value       = var.enable_bastion ? aws_instance.bastion[0].public_ip : ""
}

output "key_pair_name" {
  description = "Name of the EC2 key pair created"
  value       = aws_key_pair.onprem.key_name
}

output "iam_instance_profile_name" {
  description = "Name of the IAM instance profile attached to nodes"
  value       = aws_iam_instance_profile.onprem_node.name
}
