# Modern Terraform & OpenTofu IaC Patterns

Zero-downtime refactoring, state hygiene, and keyless CI/CD blueprints compatible with both **Terraform >= 1.10** and **OpenTofu >= 1.9**.

---

## 1. S3 Native State Locking (No DynamoDB Table Required)

```hcl
terraform {
  required_version = ">= 1.10.0"

  backend "s3" {
    bucket       = "org-tf-state-prod"
    key          = "app/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

---

## 2. Declarative Refactoring (`moved`, `import`, `removed`)

Never destroy and recreate stateful resources just to rename addresses or adopt existing infrastructure:

```hcl
moved {
  from = aws_db_instance.legacy
  to   = module.database.aws_db_instance.primary
}

import {
  to = aws_s3_bucket.assets
  id = "prod-assets-bucket"
}

removed {
  from = aws_iam_policy.deprecated
  lifecycle {
    destroy = false
  }
}
```

---

## 3. Ephemeral Secrets (Keep Credentials Out of `.tfstate`)

```hcl
ephemeral "aws_secretsmanager_secret_version" "db_pw" {
  secret_id = var.db_secret_id
}

resource "aws_db_instance" "primary" {
  engine                 = "postgres"
  storage_encrypted      = true
  password_wo            = jsondecode(ephemeral.aws_secretsmanager_secret_version.db_pw.secret_string)["password"]
  password_wo_version    = 1

  lifecycle {
    prevent_destroy = true
  }
}
```

---

## 4. Keyless OIDC GitHub Actions Plan Gate (Node.js 24 Native)

```yaml
name: Terraform Plan Audit
on:
  pull_request:
    paths:
      - "terraform/**"

permissions:
  id-token: write
  contents: read
  pull-requests: write

jobs:
  plan:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: terraform
    steps:
      - uses: actions/checkout@v6
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ secrets.AWS_OIDC_ROLE_ARN }}
          aws-region: us-east-1
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_wrapper: false
      - run: terraform fmt -check -recursive
      - run: terraform init -backend=false
      - run: terraform validate
      - run: python3 ../.skills/terraform/scripts/tf_auditor.py .
```
