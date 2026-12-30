resource "aws_secretsmanager_secret" "db_url" {
  name                    = "paper-search/db-url"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "db_url" {
  secret_id     = aws_secretsmanager_secret.db_url.id
  secret_string = "postgresql://papers:${random_password.db.result}@${aws_db_instance.db.endpoint}/papers"
}

resource "aws_secretsmanager_secret" "claude" {
  name                    = "paper-search/claude-key"
  recovery_window_in_days = 0
}