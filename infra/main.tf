terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "us-east-2"
}

resource "aws_ecr_repository" "library" {
  name         = "paper-search"
  force_delete = true
}

output "store_url" {
  value = aws_ecr_repository.library.repository_url
}
