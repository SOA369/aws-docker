variable "project_name" {
  description = "Project prefix applied to every resource Name tag (and as a Project default tag), so all resources are easy to find in the AWS console"
  type        = string
  default     = "sameh-voting-app"
}

variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "eu-central-1"
}

variable "key_name" {
  description = "Name of an existing EC2 key pair for SSH access (create it in the EC2 console or with aws ec2 create-key-pair)"
  type        = string
  # no default on purpose: you must choose your own key pair, e.g.
  # terraform apply -var='key_name=Sameh-SSH-Keys'
}

variable "instance_type" {
  description = "EC2 instance type for all three instances (t2.micro is free-tier eligible)"
  type        = string
  default     = "t2.micro"
}

variable "my_ip" {
  description = "Your public IP in CIDR form, used to restrict SSH to the frontend instance. Find it with: curl ifconfig.me"
  type        = string
  default     = "0.0.0.0/0" # tighten this to <your-ip>/32 if you can
}
