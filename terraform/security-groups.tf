# ---------- Security Groups (one per tier, per the lab) ----------

# Instance A tier: Vote/Result — HTTP/HTTPS from the internet, SSH from you.
resource "aws_security_group" "frontend" {
  name        = "frontend-sg"
  description = "Vote/Result frontend"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "SSH from my IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.my_ip]
  }

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Vote app runs on host port 8080 (result takes port 80 on this host).
  ingress {
    description = "Vote app"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-frontend-sg" }
}

# Instance B tier: Redis/Worker — SSH from frontend only, Redis (6379) from
# frontend only (vote app) — worker runs on the same host so it uses localhost.
resource "aws_security_group" "backend" {
  name        = "backend-sg"
  description = "Redis/Worker backend"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "SSH from frontend only"
    from_port       = 22
    to_port         = 22
    protocol        = "tcp"
    security_groups = [aws_security_group.frontend.id]
  }

  ingress {
    description     = "Redis from frontend (vote app) only"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.frontend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-backend-sg" }
}

# Instance C tier: PostgreSQL — SSH from frontend only, 5432 from backend (worker) only.
resource "aws_security_group" "db" {
  name        = "db-sg"
  description = "PostgreSQL database"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "SSH from frontend only"
    from_port       = 22
    to_port         = 22
    protocol        = "tcp"
    security_groups = [aws_security_group.frontend.id]
  }

  ingress {
    description     = "PostgreSQL from worker (backend) only"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.backend.id]
  }

  # The result app (instance A) reads PostgreSQL directly too.
  ingress {
    description     = "PostgreSQL from frontend (result app) only"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.frontend.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-db-sg" }
}
