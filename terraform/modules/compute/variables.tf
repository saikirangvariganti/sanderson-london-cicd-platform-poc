# =============================================================================
# Compute Module — Input Variables
# =============================================================================

variable "project_name" {
  description = "Project name prefix for all resources"
  type        = string
  default     = "sanderson-london"
}

variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
}

variable "ami_id" {
  description = "AMI ID for EC2 instances (Amazon Linux 2 or Ubuntu 22.04 LTS)"
  type        = string
  # eu-west-2 Amazon Linux 2023 — update as needed
  default     = "ami-0eb260c4d5475b901"
}

variable "instance_type" {
  description = "EC2 instance type for application nodes"
  type        = string
  default     = "t3.medium"
}

variable "monitoring_instance_type" {
  description = "EC2 instance type for the monitoring node (needs more memory for ELK)"
  type        = string
  default     = "t3.xlarge"
}

variable "app_node_count" {
  description = "Number of application nodes to create"
  type        = number
  default     = 2

  validation {
    condition     = var.app_node_count >= 1 && var.app_node_count <= 10
    error_message = "app_node_count must be between 1 and 10"
  }
}

variable "ssh_public_key" {
  description = "SSH public key material for EC2 key pair"
  type        = string
  sensitive   = true
}

variable "private_subnet_ids" {
  description = "List of private subnet IDs for node placement"
  type        = list(string)
}

variable "public_subnet_ids" {
  description = "List of public subnet IDs (used for bastion host)"
  type        = list(string)
}

variable "app_security_group_id" {
  description = "Security group ID for application nodes"
  type        = string
}

variable "monitoring_security_group_id" {
  description = "Security group ID for monitoring node"
  type        = string
}

variable "bastion_security_group_id" {
  description = "Security group ID for bastion host"
  type        = string
  default     = ""
}

variable "root_volume_size" {
  description = "Size (GB) of the root EBS volume for app nodes"
  type        = number
  default     = 30
}

variable "data_volume_size" {
  description = "Size (GB) of the data EBS volume for app nodes"
  type        = number
  default     = 50
}

variable "enable_bastion" {
  description = "Whether to create a bastion host in the public subnet"
  type        = bool
  default     = true
}

variable "sns_alarm_topic_arn" {
  description = "SNS topic ARN for CloudWatch alarm notifications"
  type        = string
  default     = ""
}

variable "common_tags" {
  description = "Common tags applied to all resources"
  type        = map(string)
  default = {
    Project   = "sanderson-london-cicd"
    ManagedBy = "terraform"
    Owner     = "devops-team"
  }
}
