# =============================================================================
# Sanderson London — Compute Module
# Provisions EC2 instances to simulate on-premises nodes.
# These instances are managed entirely via Ansible (no AWS-managed services),
# replicating the behaviour of bare-metal / VMware servers.
# =============================================================================

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  required_version = ">= 1.5.0"
}

# -----------------------------------------------------------------------------
# Key Pair for SSH access
# -----------------------------------------------------------------------------
resource "aws_key_pair" "onprem" {
  key_name   = "${var.project_name}-${var.environment}-onprem-key"
  public_key = var.ssh_public_key

  tags = var.common_tags
}

# -----------------------------------------------------------------------------
# IAM Role for EC2 instances (SSM access + CloudWatch agent)
# -----------------------------------------------------------------------------
resource "aws_iam_role" "onprem_node" {
  name = "${var.project_name}-${var.environment}-onprem-node-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
    }]
  })

  tags = var.common_tags
}

resource "aws_iam_role_policy_attachment" "ssm_core" {
  role       = aws_iam_role.onprem_node.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_role_policy_attachment" "cloudwatch_agent" {
  role       = aws_iam_role.onprem_node.name
  policy_arn = "arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy"
}

resource "aws_iam_instance_profile" "onprem_node" {
  name = "${var.project_name}-${var.environment}-onprem-node-profile"
  role = aws_iam_role.onprem_node.name

  tags = var.common_tags
}

# -----------------------------------------------------------------------------
# Application Nodes (on-prem simulation)
# -----------------------------------------------------------------------------
resource "aws_instance" "app_node" {
  count                  = var.app_node_count
  ami                    = var.ami_id
  instance_type          = var.instance_type
  key_name               = aws_key_pair.onprem.key_name
  subnet_id              = var.private_subnet_ids[count.index % length(var.private_subnet_ids)]
  vpc_security_group_ids = [var.app_security_group_id]
  iam_instance_profile   = aws_iam_instance_profile.onprem_node.name

  # EBS root volume
  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.root_volume_size
    delete_on_termination = true
    encrypted             = true

    tags = merge(var.common_tags, {
      Name = "${var.project_name}-${var.environment}-app-node-${count.index + 1}-root"
    })
  }

  # Data volume for application storage
  ebs_block_device {
    device_name           = "/dev/xvdf"
    volume_type           = "gp3"
    volume_size           = var.data_volume_size
    delete_on_termination = false
    encrypted             = true

    tags = merge(var.common_tags, {
      Name = "${var.project_name}-${var.environment}-app-node-${count.index + 1}-data"
    })
  }

  user_data = base64encode(templatefile("${path.module}/templates/userdata.sh.tpl", {
    project_name = var.project_name
    environment  = var.environment
    node_index   = count.index + 1
    node_role    = "app"
  }))

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"  # IMDSv2 required
    http_put_response_hop_limit = 1
  }

  monitoring = true

  tags = merge(var.common_tags, {
    Name     = "${var.project_name}-${var.environment}-app-node-${count.index + 1}"
    Role     = "app"
    AnsibleManaged = "true"
  })

  lifecycle {
    create_before_destroy = true
  }
}

# -----------------------------------------------------------------------------
# Monitoring Node (Prometheus + Grafana + ELK)
# -----------------------------------------------------------------------------
resource "aws_instance" "monitoring_node" {
  ami                    = var.ami_id
  instance_type          = var.monitoring_instance_type
  key_name               = aws_key_pair.onprem.key_name
  subnet_id              = var.private_subnet_ids[0]
  vpc_security_group_ids = [var.monitoring_security_group_id]
  iam_instance_profile   = aws_iam_instance_profile.onprem_node.name

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 50
    delete_on_termination = true
    encrypted             = true

    tags = merge(var.common_tags, {
      Name = "${var.project_name}-${var.environment}-monitoring-root"
    })
  }

  # Large volume for Elasticsearch data
  ebs_block_device {
    device_name           = "/dev/xvdf"
    volume_type           = "gp3"
    volume_size           = 200
    delete_on_termination = false
    encrypted             = true

    tags = merge(var.common_tags, {
      Name = "${var.project_name}-${var.environment}-monitoring-elasticsearch-data"
    })
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  monitoring = true

  tags = merge(var.common_tags, {
    Name           = "${var.project_name}-${var.environment}-monitoring-node"
    Role           = "monitoring"
    AnsibleManaged = "true"
  })
}

# -----------------------------------------------------------------------------
# Bastion Host (jump server for SSH access to private nodes)
# -----------------------------------------------------------------------------
resource "aws_instance" "bastion" {
  count                       = var.enable_bastion ? 1 : 0
  ami                         = var.ami_id
  instance_type               = "t3.micro"
  key_name                    = aws_key_pair.onprem.key_name
  subnet_id                   = var.public_subnet_ids[0]
  vpc_security_group_ids      = [var.bastion_security_group_id]
  iam_instance_profile        = aws_iam_instance_profile.onprem_node.name
  associate_public_ip_address = true

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 20
    delete_on_termination = true
    encrypted             = true
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-bastion"
    Role = "bastion"
  })
}

# -----------------------------------------------------------------------------
# CloudWatch Alarms for EC2 instances
# -----------------------------------------------------------------------------
resource "aws_cloudwatch_metric_alarm" "app_cpu_high" {
  count               = var.app_node_count
  alarm_name          = "${var.project_name}-${var.environment}-app-node-${count.index + 1}-cpu-high"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = "120"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "CPU utilisation above 80% for app node ${count.index + 1}"
  alarm_actions       = var.sns_alarm_topic_arn != "" ? [var.sns_alarm_topic_arn] : []

  dimensions = {
    InstanceId = aws_instance.app_node[count.index].id
  }

  tags = var.common_tags
}
