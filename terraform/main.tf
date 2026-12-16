terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Remote state + locking: resources created by terraform/backend/main.tf
  # (S3 bucket with versioning + DynamoDB lock table).
  backend "s3" {
    bucket         = "voting-app-tfstate-sameh-compose-project"
    key            = "voting-app/terraform.tfstate"
    region         = "eu-central-1"
    dynamodb_table = "voting-tf-lock"
    encrypt        = true
  }
}

provider "aws" {
  region = var.aws_region

  # Every resource Terraform creates automatically gets this tag —
  # one filter in the AWS console shows the whole project.
  default_tags {
    tags = {
      Project   = var.project_name
      ManagedBy = "terraform"
    }
  }
}
