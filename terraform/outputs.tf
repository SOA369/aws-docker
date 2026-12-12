# ---------- Outputs: IPs you need for ssh_config, Ansible inventory & env vars ----------

output "frontend_public_ip" {
  description = "Instance A public IP — open http://<this> in your browser for the vote app"
  value       = aws_instance.frontend.public_ip
}

output "backend_private_ip" {
  description = "Instance B private IP — REDIS_HOST for vote & worker"
  value       = aws_instance.backend.private_ip
}

output "db_private_ip" {
  description = "Instance C private IP — POSTGRES_HOST for worker & result"
  value       = aws_instance.db.private_ip
}

output "ssh_config_hint" {
  description = "Copy-paste template for ~/.ssh/config"
  value       = <<-EOT
    Host frontend-instance-1
      HostName ${aws_instance.frontend.public_ip}
      User ubuntu
      IdentityFile ~/.ssh/<your-key>.pem

    Host backend-instance-1
      HostName ${aws_instance.backend.private_ip}
      User ubuntu
      ProxyJump frontend-instance-1
      IdentityFile ~/.ssh/<your-key>.pem

    Host db-instance-1
      HostName ${aws_instance.db.private_ip}
      User ubuntu
      ProxyJump frontend-instance-1
      IdentityFile ~/.ssh/<your-key>.pem
  EOT
}
