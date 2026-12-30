resource "random_password" "db" {
  length  = 24
  special = false
}

resource "aws_db_instance" "db" {
  identifier              = "paper-search"
  engine                  = "postgres"
  engine_version          = "16"
  instance_class          = "db.t4g.micro"
  allocated_storage       = 20
  storage_type            = "gp3"
  storage_encrypted       = true
  db_name                 = "papers"
  username                = "papers"
  password                = random_password.db.result
  vpc_security_group_ids  = [aws_security_group.db.id]
  publicly_accessible     = var.my_ip != null
  backup_retention_period = 0
  skip_final_snapshot     = true
  apply_immediately       = true
}

output "db_url" {
  value     = "postgresql://papers:${random_password.db.result}@${aws_db_instance.db.endpoint}/papers"
  sensitive = true
}