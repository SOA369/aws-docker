# ---------- AMI: latest Ubuntu 24.04 (Noble) ----------
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# ---------- Instance A: frontend (Vote + Result), public subnet, bastion ----------
resource "aws_instance" "frontend" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.public.id
  vpc_security_group_ids      = [aws_security_group.frontend.id]
  key_name                    = var.key_name
  associate_public_ip_address = true

  tags = { Name = "${var.project_name}-instance-A-frontend" }
}

# ---------- Instance B: backend (Redis + Worker), private subnet ----------
# Gets a public IP only because the subnet has an IGW route (needed to pull
# images); the backend SG makes it unreachable from the internet — SSH is
# allowed only from the frontend SG (bastion chain / ProxyJump).
resource "aws_instance" "backend" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.private.id
  vpc_security_group_ids      = [aws_security_group.backend.id]
  key_name                    = var.key_name
  associate_public_ip_address = true

  tags = { Name = "${var.project_name}-instance-B-backend" }
}

# ---------- Instance C: database (PostgreSQL), private subnet ----------
# Same reasoning as instance B; db SG only accepts SSH from frontend and
# 5432 from backend.
resource "aws_instance" "db" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.private.id
  vpc_security_group_ids      = [aws_security_group.db.id]
  key_name                    = var.key_name
  associate_public_ip_address = true

  tags = { Name = "${var.project_name}-instance-C-db" }
}
