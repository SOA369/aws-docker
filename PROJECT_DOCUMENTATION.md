# 🗳️ Voting App on AWS — Project Documentation

> **Project:** Example Voting App (Vote / Result / Worker + Redis / PostgreSQL)
> **Stack:** Docker · Terraform · Ansible · AWS (EC2, VPC, S3, DynamoDB)
> **GitHub:** `aws-docker` repository · **Region:** `eu-central-1`
> **Last updated:** 12/16/2026 — project **complete**: deployed to 3× EC2, verified
> end-to-end (vote + synchronized results), then `terraform destroy` run to stop costs.
> **➡️ Live project state & how to continue in future sessions:** see [`PROJECT_STATE.md`](PROJECT_STATE.md)

---

## 1. What is this project?

The **Example Voting App** lets a user vote between two options (A or B).
It is made of **5 containers**:

| Container | Role | Technology |
|---|---|---|
| **vote** | Web page where users click to vote | Python (Flask) |
| **worker** | Reads votes from Redis and writes them to PostgreSQL | .NET / Node |
| **result** | Web page showing live results | Node.js |
| **redis** | Temporary vote queue | Redis |
| **postgres** | Persistent vote database | PostgreSQL 15 |

**Goal of the lab:** move this app from "runs on my laptop with Docker Compose"
to "runs on 3 AWS EC2 instances, provisioned by Terraform and deployed by Ansible",
with everything versioned on GitHub.

---

## 2. Project architecture

### 2.1 AWS infrastructure (what Terraform will create)

```mermaid
flowchart TB
    subgraph INTERNET["🌍 Internet"]
        USER["👤 User browser<br/>(HTTP port 80)"]
        DEV["💻 Developer machine<br/>(SSH port 22)"]
    end

    subgraph VPC["☁️ AWS VPC 10.0.0.0/16 (eu-central-1)"]
        IGW["🌐 Internet Gateway"]

        subgraph PUB["Public Subnet 10.0.1.0/24"]
            A["🖥️ Instance A — frontend<br/>Ubuntu 24.04, t2.micro<br/>SG: frontend-sg<br/>Containers: vote + result<br/>(also acts as bastion)"]
        end

        subgraph PRIV["Private Subnet 10.0.2.0/24"]
            B["🖥️ Instance B — backend<br/>SG: backend-sg<br/>Containers: redis + worker"]
            C["🖥️ Instance C — database<br/>SG: db-sg<br/>Container: postgres"]
        end
    end

    USER -->|"HTTP 80/443"| A
    DEV -->|"SSH 22 (my IP only)"| A
    DEV -.->|"ProxyJump SSH"| B
    DEV -.->|"ProxyJump SSH"| C
    A -->|"Redis 6379<br/>(SG allows frontend only)"| B
    B -->|"PostgreSQL 5432<br/>(SG allows backend only)"| C

    style A fill:#d4edda,stroke:#28a745
    style B fill:#cce5ff,stroke:#004085
    style C fill:#fff3cd,stroke:#856404
```

**Security model (one SG per tier):**

| Security group | Inbound rules |
|---|---|
| `frontend-sg` | 22 from **my IP** · 80 (result), 443 & 8080 (vote) from **anywhere** |
| `backend-sg` | 22 from **frontend-sg only** · 6379 from **frontend-sg only** |
| `db-sg` | 22 from **frontend-sg only** · 5432 from **backend-sg (worker)** and **frontend-sg (result)** |

> ℹ️ Instances B and C live in the private subnet and have an internet route
> (so they can `docker pull` images), but their security groups make them
> **unreachable from the internet** — SSH only works through Instance A
> (bastion / `ProxyJump`).

### 2.2 Application data flow

```mermaid
sequenceDiagram
    participant U as 👤 User
    participant V as vote container<br/>(Instance A)
    participant R as redis container<br/>(Instance B)
    participant W as worker container<br/>(Instance B)
    participant P as postgres container<br/>(Instance C)
    participant RES as result container<br/>(Instance A)

    U->>V: click "Vote A" / "Vote B"
    V->>R: push vote (REDIS_HOST = B private IP)
    W->>R: read votes
    W->>P: insert votes (DB_HOST = C private IP)
    RES->>P: read results (live update)
    U->>RES: see results (http://InstanceA-ip)
```

**Environment variables that connect the containers:**

| Container | Variable | Points to |
|---|---|---|
| vote | `REDIS_HOST` | Instance B **private IP** |
| worker | `REDIS_HOST` | Instance B **private IP** (via published port) |
| worker | `DB_HOST` | Instance C **private IP** |
| result | `PG_HOST` | Instance C **private IP** |

### 2.3 Remote state & locking (already live ✅)

```mermaid
flowchart LR
    TF["terraform CLI<br/>(your machine)"] -->|"reads/writes state"| S3["🪣 S3 bucket<br/>voting-app-tfstate-...<br/>(versioning ON)"]
    TF -->|"acquires lock"| DDB["🔒 DynamoDB table<br/>voting-tf-lock"]
    style S3 fill:#d4edda,stroke:#28a745
    style DDB fill:#d4edda,stroke:#28a745
```

## 3. Progress checklist

| # | Step | Status |
|---|---|---|
| 1 | Dockerize the app (Dockerfiles for vote / result / worker) | ✅ Done (provided) |
| 1.1 | `docker-compose.yml` using published images `soa369/*` | ✅ Done |
| 1.2 | Push project to GitHub (`aws-docker`) | ✅ Done |
| 1.3 | Secrets safe: `.env` in `.gitignore`, no keys in repo | ✅ Done |
| 2.0 | Terraform backend: S3 bucket (versioned) + DynamoDB lock table | ✅ **Applied** |
| 2.1 | Main Terraform: VPC, subnets, IGW, 3 SGs, 3 EC2 instances | ✅ **Applied** |
| 2.2 | `terraform apply` → 3 instances running | ✅ Done (later destroyed) |
| 3.1 | `~/.ssh/config` with `ProxyJump` through the frontend | ✅ Done |
| 3.2 | Ansible: install Docker on all 3 instances | ✅ Done — `ansible/install-docker.yml` executed |
| 3.3 | Ansible: deploy containers with correct `*_HOST` env vars | ✅ Done — `ansible/deploy.yml` executed |
| 3.4 | Verify: app reachable, votes stored in Postgres | ✅ **Verified** — vote on `:8080`, results on `:80`, live sync confirmed |
| 4 | Commit & push every change to GitHub | ✅ **Done** — all commits on `origin/main` (SSH remote via `~/.ssh/agent/soa369`) |
| 5 | Final submission: repo + demo | ✅ Done |

---

## 4. What is already achieved (details)

### 4.1 Docker Compose (local)
`docker-compose.yml` runs the whole app locally using the published images
(`soa369/vote`, `soa369/result`, `soa369/worker`, plus redis & postgres).
Health checks live in `healthchecks/`. The app is proven to work before
going to the cloud.

### 4.2 GitHub versioning
- Repository initialized and pushed; `.gitignore` protects `.env`, `*.pem`,
  terraform state, plan files (`*.tfplan`, `tftplan`).
- Convention: **one logical change per commit**, pushed after every step.

### 4.3 Terraform backend (applied ✅)
`terraform/backend/main.tf` created and applied:
- **S3 bucket** `voting-app-tfstate-sameh-compose-project` with **versioning enabled**
  (so state history can be rolled back).
- **DynamoDB table** `voting-tf-lock` for **state locking** (prevents two people
  applying at the same time).

### 4.4 Terraform main configuration (applied ✅, then destroyed)
Files in `terraform/`: `main.tf` (provider + S3 backend), `variables.tf`,
`vpc.tf`, `security-groups.tf`, `ec2.tf`, `outputs.tf`.
The stack was applied (3 × t2.micro in eu-central-1), the app was deployed via
Ansible and verified end-to-end, then `terraform destroy` was run to stop billing.
To rebuild: `terraform apply` again and refill the Ansible inventory with the new IPs.

## 5. Remaining work — NONE ✅

> **All steps below were completed and verified on 12/16/2026**, after which
> `terraform destroy` was run (EC2/VPC/SGs removed; backend S3 bucket remains —
> empty it manually for $0). The flowchart is kept as a reference for rebuilding.

```mermaid
flowchart TD
    S1["1️⃣ Commit & push<br/>(pending commit + new terraform files)"] --> S2
    S2["2️⃣ terraform plan / apply<br/>-var='key_name=YOUR_KEY'<br/>→ 3 EC2 instances"] --> S3
    S3["3️⃣ terraform output<br/>→ record IPs + ssh_config"] --> S4
    S4["4️⃣ Configure ~/.ssh/config<br/>ProxyJump: frontend → backend/db<br/>test: ssh X 'hostname'"] --> S5
    S5["5️⃣ Ansible inventory.ini<br/>3 hosts grouped: frontend/backend/db"] --> S6
    S6["6️⃣ install-docker.yml<br/>Docker + compose on all hosts"] --> S7
    S7["7️⃣ deploy.yml<br/>redis+worker on B · postgres on C ·<br/>vote+result on A (with *_HOST env)"] --> S8
    S8["8️⃣ Verify<br/>http://A-ip loads · vote → worker → postgres<br/>docker logs, docker exec env, telnet"] --> S9
    S9["9️⃣ Final commit/push + demo<br/>(15 min: plan, layout, playbooks, live URL)"]

    style S2 fill:#cce5ff,stroke:#004085
    style S7 fill:#cce5ff,stroke:#004085
    style S9 fill:#d4edda,stroke:#28a745
```

### Step details

**2. Apply the infrastructure**
```bash
cd terraform
terraform plan  -var='key_name=YOUR_KEY_PAIR'
terraform apply -var='key_name=YOUR_KEY_PAIR'
terraform output          # gives the 3 IPs + ssh_config template
```

**3. SSH access (bastion chain)** — use the template printed by
`terraform output`. Test each host: `ssh frontend-instance-1 "hostname"`.

**4–7. Ansible** (playbooks are written — fill in the inventory, then run):
```bash
cd ansible
# 1. inventory.ini: replace every CHANGE_ME with values from `terraform output`
# 2. secrets: cp group_vars/all.yml.example group_vars/all.yml
#    and set db_password (same as DB_PASSWORD in your root .env)
ansible-playbook install-docker.yml   # Docker + compose plugin on all 3 hosts
ansible-playbook deploy.yml           # containers, tier by tier (C → B → A)
```
- **Instance C:** `postgres:18-alpine` (published on 5432, named volume `pg-data`)
- **Instance B:** `redis:alpine` (6379, `--protected-mode no` since vote connects remotely)
  + `worker` (`REDIS_HOST=<B ip>`, `DB_HOST=<C ip>`)
- **Instance A:** `vote` (`REDIS_HOST=<B ip>`, host port **8080**)
  + `result` (`PG_HOST=<C ip>`, host port **80**)
- Playbooks are idempotent: containers are only created if they don't exist yet.

**8. Verification**
- Vote: `http://<InstanceA-public-ip>:8080` · Results: `http://<InstanceA-public-ip>`
  → vote → check the result page updates.
- `docker logs <container>` on each instance.
- `docker exec -it <container> env` → confirm host variables.
- `telnet <B private IP> 6379` / `telnet <C private IP> 5432` from the right tier.

**9. Submission:** clean repo (no secrets), 15-minute demo covering:
Terraform plan output → subnet/EC2 layout → Ansible playbooks → live app URL.

---

## 6. Repository structure

```
example-voting-app/
├── PROJECT_STATE.md           # 📌 live status + next steps (read this first each session!)
├── docker-compose.yml        # local run with published images
├── healthchecks/             # redis.sh, postgres.sh
├── vote/                     # Python Flask voting app (+ Dockerfile)
├── result/                   # Node.js results app (+ Dockerfile)
├── worker/                   # .NET worker (+ Dockerfile)
├── ansible/
│   ├── ansible.cfg              # points at inventory.ini
│   ├── inventory.ini            # 3 hosts by role — fill IPs from terraform output
│   ├── group_vars/
│   │   └── all.yml.example      # copy to all.yml (gitignored) + set db_password
│   ├── install-docker.yml       # Docker + compose plugin on all hosts
│   └── deploy.yml               # postgres→C · redis+worker→B · vote+result→A
├── terraform/
│   ├── backend/main.tf       # ✅ S3 state bucket + DynamoDB lock (applied)
│   ├── main.tf               # provider + S3 backend config
│   ├── variables.tf          # region, key_name, instance_type, my_ip
│   ├── vpc.tf                # VPC, 2 subnets, IGW, route tables
│   ├── security-groups.tf    # frontend-sg, backend-sg, db-sg
│   ├── ec2.tf                # 3 × Ubuntu 24.04 t2.micro
│   └── outputs.tf            # IPs + ssh_config template
├── PROJECT_DOCUMENTATION.md  # ← this file
└── .gitignore                # protects .env, *.pem, tfstate, plan files
```

---

## 7. Important notes & warnings

- **💰 Free tier:** 3 × t2.micro exceeds the 750 h/month combined allowance —
  expect a few dollars per month, or run `terraform destroy` when finished.
- **🔑 Key pair:** `key_name` must match a key pair whose `.pem` you possess.
  Never commit the `.pem` (already covered by `.gitignore`).
- **🌐 `my_ip` variable:** restricts SSH on the frontend. Set it to
  `<your-public-ip>/32` (`curl ifconfig.me`) for better security.
- **📦 Git:** after every file change → `git add <files> && git commit -m "..." && git push`.
  Use `>>` (not `>`) when appending to files, and `git restore <file>` to undo mistakes.
- **🧹 Cleanup:** destroying the EC2/VPC stack (`terraform destroy`) does NOT
  delete the backend bucket — empty it manually if you want zero cost.


