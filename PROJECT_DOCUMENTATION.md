# Project Documentation — Example Voting App on AWS

This repository contains the Example Voting App, deployed across three AWS EC2
instances with Terraform and Ansible. The infrastructure was built, deployed and
verified end-to-end in December 2026, and has since been torn down with
`terraform destroy` to avoid ongoing charges. This document describes the
architecture and how to bring the stack back up if needed.

Related files:

- `PROJECT_STATE.md` — current status and session history
- `README.md` — general overview and local usage

## 1. The application

The voting app lets a user vote between two options (A or B). It consists of
five containers:

| Container  | Role                                              | Technology    |
|------------|-------------------------------------------------|---------------|
| vote       | Web page where users cast votes                 | Python (Flask)|
| worker     | Reads votes from Redis, writes them to Postgres | .NET / Node   |
| result     | Web page showing live results                   | Node.js       |
| redis      | Temporary vote queue                            | Redis         |
| postgres   | Persistent vote storage                         | PostgreSQL 15 |

The goal of the project was to take this app from a local Docker Compose setup
to three EC2 instances provisioned by Terraform and configured by Ansible, with
everything versioned on GitHub.

## 2. Architecture

### 2.1 AWS infrastructure

The Terraform configuration creates a VPC with two subnets and three instances:

- Instance A (frontend) — public subnet, runs the vote and result containers,
  doubles as a bastion host for SSH access
- Instance B (backend) — private subnet, runs redis and the worker
- Instance C (database) — private subnet, runs postgres

```mermaid
flowchart TB
    subgraph VPC["AWS VPC 10.0.0.0/16 (eu-central-1)"]
        IGW[Internet Gateway]

        subgraph PUB["Public Subnet 10.0.1.0/24"]
            A[Instance A - frontend<br/>Ubuntu 24.04, t2.micro<br/>vote + result, also bastion]
        end

        subgraph PRIV["Private Subnet 10.0.2.0/24"]
            B[Instance B - backend<br/>redis + worker]
            C[Instance C - database<br/>postgres]
        end
    end

    USER[User browser] -->|HTTP 80/443| A
    DEV[Developer machine] -->|SSH 22, my IP only| A
    DEV -.->|ProxyJump| B
    DEV -.->|ProxyJump| C
    A -->|Redis 6379| B
    B -->|PostgreSQL 5432| C
```

Security model — one security group per tier:

| Security group | Inbound rules |
|----------------|---------------|
| frontend-sg    | 22 from my IP; 80 (result), 443 and 8080 (vote) from anywhere |
| backend-sg     | 22 and 6379 from frontend-sg only |
| db-sg          | 22 from frontend-sg; 5432 from backend-sg (worker) and frontend-sg (result) |

Instances B and C sit in the private subnet and have an internet route so they
can pull images, but their security groups make them unreachable from the
internet. SSH access goes through Instance A via ProxyJump.

### 2.2 Application data flow

```mermaid
sequenceDiagram
    participant U as User
    participant V as vote (Instance A)
    participant R as redis (Instance B)
    participant W as worker (Instance B)
    participant P as postgres (Instance C)
    participant RES as result (Instance A)

    U->>V: click Vote A / Vote B
    V->>R: push vote (REDIS_HOST = B private IP)
    W->>R: read votes
    W->>P: insert votes (DB_HOST = C private IP)
    RES->>P: read results (live update)
    U->>RES: see results
```

The containers are wired together with environment variables:

| Container | Variable     | Points to                          |
|-----------|--------------|-----------------------------------|
| vote      | REDIS_HOST   | Instance B private IP             |
| worker    | REDIS_HOST   | Instance B private IP             |
| worker    | DB_HOST      | Instance C private IP             |
| result    | PG_HOST      | Instance C private IP             |

### 2.3 Terraform remote state

Terraform state is stored in an S3 bucket
(`voting-app-tfstate-sameh-compose-project`) with versioning enabled, and
locking is handled by a DynamoDB table (`voting-tf-lock`). The backend was
created separately from the main infrastructure and survives `terraform
destroy`, so it does not need to be rebuilt.

## 3. Completed work

| Step | Description | Status |
|------|-------------|--------|
| 1    | Dockerize the app; compose file using published soa369/* images | done |
| 2    | Push project to GitHub, keep secrets out of the repo (.gitignore) | done |
| 3    | Terraform backend: S3 state bucket + DynamoDB lock table | applied |
| 4    | Main Terraform: VPC, subnets, IGW, security groups, 3 EC2 instances | applied, then destroyed |
| 5    | SSH config with ProxyJump through the frontend instance | done |
| 6    | Ansible: install Docker on all hosts, deploy containers | done |
| 7    | End-to-end verification (vote + synchronized results) | done, 12/16/2026 |
| 8    | Commit and push all changes | done |

## 4. Notes on the implementation

### Docker Compose (local)

`docker-compose.yml` runs the whole app locally using the published images
(`soa369/vote`, `soa369/result`, `soa369/worker`, plus redis and postgres).
Health checks are in `healthchecks/`.

### GitHub

The repository is pushed to `origin/main`. The `.gitignore` excludes `.env`,
`*.pem`, terraform state and plan files. The convention followed in this
project is one logical change per commit, pushed after each step.

### Terraform

`terraform/backend/main.tf` creates the state bucket (versioned, so state
history can be rolled back) and the DynamoDB lock table. The main configuration
lives in `terraform/`: `main.tf`, `variables.tf`, `vpc.tf`,
`security-groups.tf`, `ec2.tf`, `outputs.tf`. It was applied successfully, the
app was deployed and verified, and `terraform destroy` was run afterwards.

### Ansible

The app is split across three hosts, so docker-compose (single-host) does not
apply. The playbooks use `docker run` with `docker inspect` guards for
idempotency: containers are only created if they do not already exist. To
redeploy with a changed config, remove the container on the host first
(`docker rm -f <name>`).

- Instance C: `postgres:18-alpine` on 5432, named volume `pg-data`
- Instance B: `redis:alpine` on 6379, started with `--protected-mode no`
  (acceptable because backend-sg restricts 6379 to the frontend SG), plus the
  worker with `REDIS_HOST` and `DB_HOST` set
- Instance A: vote on host port 8080 and result on host port 80, both
  containers listening on 80 internally

## 5. How to rebuild the stack

1. Apply the infrastructure:

   ```bash
   cd terraform
   terraform plan  -var='key_name=YOUR_KEY_PAIR'
   terraform apply -var='key_name=YOUR_KEY_PAIR'
   terraform output   # prints the three instance IPs and an ssh_config template
   ```

2. Set up SSH access. Use the template from `terraform output` in
   `~/.ssh/config` and test each host with `ssh <host> "hostname"`.

3. Prepare Ansible:

   ```bash
   cd ansible
   # inventory.ini: replace the CHANGE_ME entries with the terraform outputs
   # secrets: cp group_vars/all.yml.example group_vars/all.yml
   #          and set db_password (same as DB_PASSWORD in the root .env)
   ansible-playbook install-docker.yml
   ansible-playbook deploy.yml
   ```

4. Verify: open `http://<InstanceA-public-ip>:8080`, cast a vote, and check
   that `http://<InstanceA-public-ip>` updates. Useful checks: `docker logs
   <container>` on each instance, `docker exec -it <container> env` to confirm
   the host variables, and `telnet` against the private IPs from the right tier.

## 6. Repository structure

```
example-voting-app/
├── PROJECT_STATE.md           # status and session history
├── docker-compose.yml         # local run with published images
├── healthchecks/              # redis.sh, postgres.sh
├── vote/                      # Python Flask voting app + Dockerfile
├── result/                    # Node.js results app + Dockerfile
├── worker/                    # .NET worker + Dockerfile
├── ansible/
│   ├── ansible.cfg            # points at inventory.ini
│   ├── inventory.ini          # three hosts by role
│   ├── group_vars/
│   │   └── all.yml.example    # copy to all.yml (gitignored), set db_password
│   ├── install-docker.yml     # Docker + compose plugin on all hosts
│   └── deploy.yml             # postgres to C, redis+worker to B, vote+result to A
├── terraform/
│   ├── backend/main.tf        # S3 state bucket + DynamoDB lock (applied)
│   ├── main.tf                # provider + S3 backend config
│   ├── variables.tf           # region, key_name, instance_type, my_ip
│   ├── vpc.tf                 # VPC, two subnets, IGW, route tables
│   ├── security-groups.tf     # frontend-sg, backend-sg, db-sg
│   ├── ec2.tf                 # three Ubuntu 24.04 t2.micro instances
│   └── outputs.tf             # IPs + ssh_config template
├── PROJECT_DOCUMENTATION.md   # this file
└── .gitignore                 # excludes .env, *.pem, tfstate, plan files
```

## 7. Costs and security notes

- Three t2.micro instances exceed the free tier allowance of 750 hours/month
  combined; expect a few dollars per month, or run `terraform destroy` when
  finished.
- `key_name` must match a key pair whose `.pem` file you hold. The `.pem` must
  never be committed (already covered by `.gitignore`).
- The `my_ip` variable restricts SSH on the frontend. Set it to your public IP
  in `/32` form (`curl ifconfig.me`).
- `terraform destroy` removes the EC2/VPC stack but not the backend S3 bucket
  or the DynamoDB lock table. Empty and delete them manually if you want to
  drop to zero cost.