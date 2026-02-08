# AWS Deployment

This document describes how to deploy the Frontier Conjecture FastAPI app to AWS using **ECS Fargate**, an **Application Load Balancer**, and **ECR** for the container image. Infrastructure is defined with **Terraform**; CI/CD is handled by **GitHub Actions**.

## Architecture

- **ECR**: Docker image repository for the app (production image built with `--target prod`).
- **ECS Fargate**: Runs the app as a serverless container; no EC2 to manage.
- **ALB**: Terminates external traffic and forwards to the ECS service; health checks on `/health`.
- **VPC**: Minimal VPC with two public subnets and an Internet Gateway (Fargate tasks use public IPs to pull images and reach the internet).

Optional: API keys and secrets can be stored in **AWS Systems Manager Parameter Store** (or Secrets Manager) and injected into the task definition; see [Secrets](#secrets) below.

## Prerequisites

- **AWS account** and credentials with permissions to create ECR, ECS, ALB, VPC, IAM, and CloudWatch.
- **Terraform** >= 1.5 and **AWS CLI** installed locally.
- **Docker** for building the image (or use GitHub Actions to build and push).

## One-time setup

### 1. Terraform

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars: set aws_region, environment, etc.
terraform init
terraform plan
terraform apply
```

After `apply`, note the outputs:

- `ecr_repository_url` — use this to push the app image.
- `app_url` — base URL of the app (ALB DNS name; HTTP).
- `ecs_cluster_name`, `ecs_service_name` — used by the deploy workflow.

### 2. Build and push the first image

The ECS task definition uses the image tag from `app_image_tag` (default `latest`). Push a production image so the service can start:

```bash
# From repo root
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account_id>.dkr.ecr.<region>.amazonaws.com
docker build -f docker/python.Dockerfile --target prod -t <ecr_repository_url>:latest .
docker push <ecr_repository_url>:latest
```

Replace `<ecr_repository_url>` with the Terraform output `ecr_repository_url`, and `<region>` / `<account_id>` with your values.

### 3. GitHub Actions (optional)

To deploy on every push to `main`:

1. **AWS credentials**
   - **OIDC (recommended):** Create an IAM role that trusts GitHub OIDC and has policies to push to ECR and update the ECS service. Set the role ARN as repo secret `AWS_ROLE_ARN`. In the workflow, `configure-aws-credentials` uses `role-to-assume: ${{ secrets.AWS_ROLE_ARN }}`.
   - **Access keys:** Set repo secrets `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`, and in the workflow use `aws-access-key-id` / `aws-secret-access-key` instead of `role-to-assume`.

2. **Workflow env**
   - In `.github/workflows/deploy-aws.yml`, set `ECS_CLUSTER` and `ECS_SERVICE` to match your Terraform outputs (e.g. `frontier-conjecture-staging-cluster` and `frontier-conjecture-staging-service`), and `ECR_REPOSITORY` to your ECR repository name.

After that, pushes to `main` (or manual `workflow_dispatch`) build the image, push to ECR, and run `aws ecs update-service --force-new-deployment`.

## Environment variables and secrets

The app reads configuration from the environment (see `config/security.yaml` and the code). Important variables include:

| Variable | Purpose |
|----------|--------|
| `OPENAI_API_KEY` | OpenAI (or compatible) API key |
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `GOOGLE_API_KEY` or `GEMINI_API_KEY` | Google/Gemini API key |
| `FORMAL_PROOF_ENDPOINT` | Optional formal proof service URL |
| `LEAN_WORKDIR` | Path to Lean project (optional; demos that run Lean need this) |
| `LEANDOJO_INDEX` | Optional LeanDojo index path |
| `MAX_API_CALLS_PER_RUN` | Cap on API calls per run |

**In production, never commit API keys.** Options:

1. **Task definition environment**  
   Add `environment` or `secrets` blocks to the container definition in `infra/terraform/ecs.tf`. For secrets, reference SSM parameters:

   ```hcl
   secrets = [
     { name = "OPENAI_API_KEY", valueFrom = "arn:aws:ssm:${local.region}:${local.account_id}:parameter/${var.app_name}/OPENAI_API_KEY" }
   ]
   ```

2. **SSM Parameter Store**  
   Store each value as a SecureString parameter under e.g. `frontier-conjecture/OPENAI_API_KEY`. Grant the ECS task execution role permission to `ssm:GetParameters` on that path (see commented block in `ecs.tf`), and reference them in the task definition as above.

3. **Secrets Manager**  
   Same idea: create a secret, grant the task execution role read access, and reference it in the task definition `secrets` block.

## Updating the deployment

- **Code/config only:** Push to `main`; if the deploy workflow is configured, it will build, push, and force a new ECS deployment.
- **Infrastructure only:** Change Terraform under `infra/terraform`, then `terraform plan` and `terraform apply`.
- **New image tag:** Set `app_image_tag` in `terraform.tfvars` (or override) and apply; then push an image with that tag, or run the deploy workflow so it pushes `latest` and the workflow’s force-new-deployment pulls it.

## Cost and operations

- **Fargate:** Billed per vCPU and memory per second. Default Terraform uses 512 CPU and 1024 MB; adjust `cpu` and `memory_mb` in `variables.tf` or `terraform.tfvars`.
- **ALB:** Small hourly charge plus LCU usage.
- **ECR:** Storage and data transfer; lifecycle policy in Terraform keeps the last N images to limit storage.
- **Logs:** CloudWatch log group `/ecs/<name>` with 14-day retention; adjust in `ecs.tf` if needed.

## GPU and proof workers

Fargate does not support GPU. For DeepSeek-Prover-V2 or other GPU-backed provers:

- Run proof workers on **EC2 with GPU** (e.g. g5.xlarge with A10G) or use a **hosted model API** and keep the app on Fargate.
- Set `FORMAL_PROOF_ENDPOINT` (and optionally `FORMAL_PROOF_MODEL`) so the app calls your GPU-backed service; the proof-worker contract is `POST /api/proof/prove` (goal + context → tactic_script + lean_result).
- For parallel proof search, enqueue jobs via `POST /api/jobs` and poll `GET /api/jobs/{job_id}`; run multiple worker processes or a separate worker service that pulls from the same queue.

## HTTPS (optional)

The Terraform setup exposes the app over HTTP. For HTTPS:

1. Request or import a certificate in **AWS Certificate Manager (ACM)**.
2. Add an HTTPS listener to the ALB (port 443) with that certificate and forward to the same target group.
3. Optionally add a **Route 53** alias record pointing your domain to the ALB, and redirect HTTP → HTTPS in the ALB.

## Local vs production Docker image

- **Local / docker-compose:** Uses the `dev` target (reload enabled, default when using `docker compose up --build`).
- **AWS / production:** Build with `--target prod` for no reload, non-root user, and a container HEALTHCHECK used by ECS and the ALB.

```bash
# Production image
docker build -f docker/python.Dockerfile --target prod -t frontier-python:prod .
```
