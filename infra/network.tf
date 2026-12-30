data "aws_vpc" "main" {
  default = true
}

variable "my_ip" {
  type    = string
  default = null
}

resource "aws_security_group" "api" {
  name   = "paper-search-api"
  vpc_id = data.aws_vpc.main.id
}

resource "aws_vpc_security_group_egress_rule" "api_out" {
  security_group_id = aws_security_group.api.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

resource "aws_security_group" "db" {
  name   = "paper-search-db"
  vpc_id = data.aws_vpc.main.id
}

resource "aws_vpc_security_group_ingress_rule" "db_from_api" {
  security_group_id            = aws_security_group.db.id
  referenced_security_group_id = aws_security_group.api.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "db_from_me" {
  count             = var.my_ip == null ? 0 : 1
  security_group_id = aws_security_group.db.id
  cidr_ipv4         = "${var.my_ip}/32"
  from_port         = 5432
  to_port           = 5432
  ip_protocol       = "tcp"
}