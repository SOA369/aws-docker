# 📌 PROJECT_STATE.md — Work Process & Continuity File

> **Purpose:** This file is the single source of truth for *where the project stands right now*.
> It is meant to be updated at the end of **every** working session, so any future session
> (human or AI assistant) can continue instantly — no re-explaining needed.
>
> **How to resume:** start the next session with → *"Read PROJECT_STATE.md and continue from there."*
> **Companion docs:** `PROJECT_DOCUMENTATION.md` = architecture & learning reference ·
> `README.md` = repo overview.

---

## 1. Project snapshot

| Item | Value |
|---|---|
| Project | Example Voting App (vote / result / worker / redis / postgres) |
| Goal | Run the app across **3 EC2 instances** (A=frontend, B=backend, C=db) provisioned by Terraform, deployed by Ansible |
| Repo | `https://github.com/soa369/aws-docker` (public) |
| Remote | SSH: `git@github.com:SOA369/aws-docker.git` |
| Branch / HEAD | `main` — pending commit for worker Dockerfile fix + this doc update |
| AWS region | `eu-central-1` |
| Terraform backend | S3 bucket (versioned) + DynamoDB lock table — **already created & applied** (see `terraform/main.tf`) |
| Terraform infra | Files written & `terraform validate` passes — **NOT applied yet** (needs user's AWS creds + `key_name` var) |
| Ansible | Complete: `ansible/{ansible.cfg,inventory.ini,install-docker.yml,deploy.yml,group_vars/}` — inventory still has `CHANGE_ME` placeholders |
| Last updated | 12/15/2026 |

## 2. Environment facts (this machine)

- Working dir: `/mnt/1246/example-voting-app` · user `soa`
- GitHub SSH key: `~/.ssh/agent/soa369` (ED25519, fingerprint `SHA256:9zM7ZJfABvUExRp9ClhJVKooJduCSyT8O2fnbKWGi7s`, has a **passphrase**)
- `~/.ssh/config` has: `Host github.com` → that key, `IdentitiesOnly yes`; also `Host aws_ubuntu`
- `terraform` and `ansible-playbook` are installed and working locally
- Secrets: root `.env` and `ansible/group_vars/all.yml` are **gitignored** — never commit them
- Docker Hub images published under: `soa369/vote`, `soa369/result`, `soa369/worker`

## 3. Key architecture decisions (why things are the way they are)

1. **3 separate EC2 hosts, one per tier** (A=frontend/vote+result, B=backend/redis+worker, C=db/postgres) — private instances reachable only via ProxyJump through A.
2. **Plain `docker run` in Ansible instead of docker-compose** — the app is split across 3 hosts, so compose (single-host) doesn't fit; playbooks use `docker inspect` guards for idempotency (no extra collections needed).
3. **Env var names (verified from source code — do NOT guess):** vote → `REDIS_HOST`; worker → `REDIS_HOST`, `DB_HOST`, `DB_PASSWORD`; result → `PG_HOST`, `PG_PASSWORD`.
4. **Port mapping:** result → host **80**, vote → host **8080** (both containers listen on 80 internally).
5. **Redis runs `--protected-mode no`** without auth — safe only because `backend-sg` limits 6379 to the frontend SG.
6. **Security groups (fixed this session):** `db-sg` allows 5432 from frontend SG too (result reads Postgres directly); `frontend-sg` allows 8080 (vote).

## 4. Completed work log

| Date | What happened |
|---|---|
| (earlier) | App dockerized locally, images published, repo created & pushed; Terraform backend (S3+DynamoDB) created & applied; main infra files written; 2 local commits pending |
| 12/13 | Built the whole `ansible/` layer (cfg, inventory, group_vars example, install-docker.yml, deploy.yml); fixed 2 SG gaps in `terraform/security-groups.tf`; `.gitignore` covers `ansible/group_vars/all.yml`; updated `PROJECT_DOCUMENTATION.md`; validated (`terraform validate` ✅, `ansible --syntax-check` ✅) |
| | 12/15 | Fixed accidentally corrupted Dockerfiles (WORKDIR had been replaced with the host path `/mnt/1246/example-voting-app/app`; vote EXPOSE and result PORT/EXPOSE drifted to 81) — restored to `/usr/local/app` + port 80; removed stray empty `app/` dir; added `libgssapi-krb5-2` to worker runtime image; rebuilt all 3 images, recreated compose stack, verified end-to-end (vote → redis → worker → postgres), re-pushed `soa369/{vote,result,worker}:latest` to Docker Hub |
| 12/13 | Git remote switched HTTPS→SSH; new key `soa369` registered on GitHub; **all commits pushed**, `main` == `origin/main` @ `232e5d0` |

## 5. ▶️ NEXT STEPS (in order — start here next session)

1. **`terraform apply`** (needs user's AWS credentials configured):
   `cd terraform && terraform apply -var='key_name=<EXISTING_KEYPAIR_NAME>'`
   (optional: `-var="my_ip=$(curl -s ifconfig.me)/32"` to restrict SSH)
2. **Fill the inventory** from `terraform output` → replace every `CHANGE_ME` in
   `ansible/inventory.ini` (frontend public IP, backend/db private IPs, `ansible_ssh_private_key_file` path to the `.pem`).
3. **Secrets:** `cp ansible/group_vars/all.yml.example ansible/group_vars/all.yml` → set `db_password` (must match `DB_PASSWORD` in root `.env` used by the deploy).
4. **Deploy:** `cd ansible && ansible-playbook install-docker.yml && ansible-playbook deploy.yml`
5. **Verify:** vote at `http://<frontend-ip>:8080`, results at `http://<frontend-ip>`; play a vote and watch results update.
6. **Commit** any changes from this phase and push; **update this file**.

## 6. Known gotchas

- `soa369` key has a passphrase → git ops may prompt; run `ssh-add ~/.ssh/agent/soa369` if it becomes annoying.
- `ssh -T git@github.com` exits with code **1 even on success** — read the "successfully authenticated" line, not the exit code.
- GitHub SSH username is always `git`, never the account name.
- Terraform state lives in S3/DynamoDB — never run `terraform init` from scratch without the backend config in `main.tf`.
- `.env` (root) contains `DB_PASSWORD` etc. — keep it out of git; `ansible/group_vars/all.yml` must be created from the `.example` and is gitignored.
- Playbook idempotency = containers are only created when missing; to redeploy with new config, `docker rm -f <name>` on the host first.
- Local machine: host port **80 is occupied by Apache2** (`apache2.service`) — anything binding host port 80 locally will fail (compose uses 8080/8081, so no conflict; only relevant if you map result to 80 locally).

## 7. Working conventions

- One logical change per commit; imperative message; commit **and push** after each verified change.
- Never commit: `.env`, `*.pem`, keys, `ansible/group_vars/all.yml`, `terraform.tfplan`, `terraform/.terraform/`.
- After any meaningful change: update `PROJECT_DOCUMENTATION.md` (concepts/architecture) **and** this file (status/next steps + work-log row + "Last updated" date).
- Validate before committing: `terraform validate` (in `terraform/`) and `ansible-playbook --syntax-check` (in `ansible/`).