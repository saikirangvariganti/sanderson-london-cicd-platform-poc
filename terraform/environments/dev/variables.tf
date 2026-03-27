# =============================================================================
# Dev Environment — Input Variables
# =============================================================================

variable "project_name" {
  description = "Project name prefix"
  type        = string
  default     = "sanderson-london"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region to deploy resources"
  type        = string
  default     = "eu-west-2"
}

variable "vpc_cidr" {
  description = "VPC CIDR block"
  type        = string
  default     = "10.0.0.0/16"
}

variable "availability_zones" {
  description = "AZs to use"
  type        = list(string)
  default     = ["eu-west-2a", "eu-west-2b", "eu-west-2c"]
}

variable "public_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}

variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.11.0/24", "10.0.12.0/24", "10.0.13.0/24"]
}

variable "data_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.21.0/24", "10.0.22.0/24", "10.0.23.0/24"]
}

variable "enable_nat_gateway" {
  type    = bool
  default = true
}

variable "enable_flow_logs" {
  type    = bool
  default = true
}

variable "ami_id" {
  description = "AMI ID for EC2 instances"
  type        = string
  default     = "ami-0eb260c4d5475b901"
}

variable "instance_type" {
  type    = string
  default = "t3.medium"
}

variable "monitoring_instance_type" {
  type    = string
  default = "t3.xlarge"
}

variable "app_node_count" {
  type    = number
  default = 2
}

variable "ssh_public_key" {
  description = "SSH public key for EC2 access"
  type        = string
  sensitive   = true
}

variable "enable_bastion" {
  type    = bool
  default = true
}

variable "alert_email_addresses" {
  description = "Email addresses to receive SNS alert notifications"
  type        = list(string)
  default     = []
}
