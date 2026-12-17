# Project State

Status file for the Example Voting App project. It records where things stand,
the decisions that were made along the way, and a log of work sessions. It is
updated at the end of each working session.

Companion documents: `PROJECT_DOCUMENTATION.md` (architecture and reference),
`README.md` (repo overview).

## 1. Snapshot

| Item              | Value |
|-------------------|-------|
| Project           | Example Voting App (vote / result / worker / redis / postgres) |
| Goal              | Run the app on three EC2 instances (frontend / backend / db), provisioned by Terraform, deployed by Ansible |
| Repository        | https://github.com/soa369/aws-docker (public), SSH remote git@github.com:SOA369/aws-docker.git |
| Branch            | main |
| AWS region        | eu-central-1 |
| Terraform backend | S3 bucket (versioned) + DynamoDB lock table, created and applied; not deleted by `terraform destroy` |
| Terraform infra   | Applied, verified, then destroyed |
| Ansible           | Complete; Docker installed and all five containers deployed successfully |
| App status        | Verified end-to-end: voting worked on both mapped ports, results synchronized live |
| Last updated      | 12/16/2026 |

## 2. Environment

- Working directory: `/mnt/1246/example-voting-app`, user `soa`
- GitHub SSH key: `~/.ssh/agent/soa369` (ED25519, fingerprint
  `SHA256:9zM7ZJfABvUExRp9ClhJVKooJduCSyT8O2fnbKWGi7s`, passphrase-protected)
- `~/.ssh/config` maps `Host github.com` to that key with `IdentitiesOnly yes`,
  and defines `Host aws_ubuntu`
- `terraform` and `ansible-playbook` are installed and working locally
- The root `.env` and `ansible/group_vars/all.yml` are gitignored; they must
  never be committed
- Docker Hub images are published under `soa369/vote`, `soa369/result`,
  `soa369/worker`

## 3. Key design decisions

1. Three separate EC2 hosts, one per tier: frontend (vote + result), backend
   (redis + worker), database (postgres). The private instances are reachable
   only via ProxyJump through the frontend.
2. Plain `docker run` in Ansible instead of docker-compose, because the app is
   split across three hosts. Idempotency comes from `docker inspect` guards,
   which avoids extra collections.
3. Environment variable names, verified from the source code: vote uses
   `REDIS_HOST`; worker uses `REDIS_HOST`, `DB_HOST`, `DB_PASSWORD`; result
   uses `PG_HOST`, `PG_PASSWORD`.
4. Port mapping: result on host port 80, vote on host port 8080 (both
   containers listen on 80 internally).
5. Redis runs with `--protected-mode no` and no auth. This is only safe
   because backend-sg restricts port 6379 to the frontend security group.
6. Security group corrections made along the way: db-sg allows 5432 from the
   frontend SG as well (the result app reads postgres directly), and
   frontend-sg allows 8080 for vote.

## 4. Work log

- Earlier sessions: the app was dockerized locally, images published, the repo
  created and pushed, and the Terraform backend (S3 + DynamoDB) created and
  applied. The main infrastructure files were written.
- 12/13: built the `ansible/` layer (config, inventory, group_vars example,
  install-docker.yml, deploy.yml). Fixed two gaps in the security groups in
  `terraform/security-groups.tf`. Updated `.gitignore` to cover
  `ansible/group_vars/all.yml`. Validated with `terraform validate` and
  `ansible-playbook --syntax-check`. Also switched the git remote from HTTPS
  to SSH with the new `soa369` key; all commits were pushed.
- 12/15: fixed accidentally corrupted Dockerfiles (WORKDIR had been replaced
  with the host path, and the vote EXPOSE / result PORT had drifted to 81);
  restored `/usr/local/app` and port 80. Removed a stray empty `app/`
  directory. Added `libgssapi-krb5-2` to the worker runtime image. Rebuilt all
  three images, recreated the compose stack, verified end-to-end, and
  re-pushed `soa369/{vote,result,worker}:latest` to Docker Hub.
- 12/16: ran `terraform apply` (frontend 18.196.63.209, backend 10.0.2.141,
  db 10.0.2.57, all t2.micro, SSH verified). Filled in the inventory and
## 5. Status

The project is complete. All phases were done and verified: Terraform
infrastructure applied, Ansible deployed all five containers, voting and live
results confirmed end-to-end, and the infrastructure destroyed.

Optional follow-ups:

1. To rebuild the app: `cd terraform && terraform apply -var='key_name=Sameh-SSH-Keys'`.
   New IPs will be assigned, so `ansible/inventory.ini` needs to be refilled
   and both playbooks rerun.
2. For zero cost: `terraform destroy` does not delete the backend S3 bucket
   (`voting-app-tfstate-sameh-compose-project`) or the DynamoDB lock table.
   Empty and delete them manually if needed.

## 6. Known issues and gotchas

- The `soa369` key has a passphrase, so git operations may prompt;
  `ssh-add ~/.ssh/agent/soa369` avoids repeated prompts.
- `ssh -T git@github.com` exits with code 1 even on success; check the
  "successfully authenticated" line rather than the exit code.
- The GitHub SSH username is always `git`, never the account name.
- Terraform state lives in S3/DynamoDB; do not run `terraform init` from
  scratch without the backend config in `main.tf`.
- The root `.env` contains `DB_PASSWORD` and similar; keep it out of git.
  `ansible/group_vars/all.yml` is created from the `.example` file and is
  gitignored.
- Playbook idempotency means containers are only created when missing. To
  redeploy with new config, `docker rm -f <name>` on the host first.
- On this machine, host port 80 is occupied by Apache2. The compose setup uses
  8080/8081 so there is no conflict, but mapping result to 80 locally would
  fail.

## 7. Conventions

- One logical change per commit, imperative message, commit and push after
  each verified change.
- Never commit `.env`, `*.pem`, keys, `ansible/group_vars/all.yml`,
  `terraform.tfplan`, or `terraform/.terraform/`.
- After a meaningful change, update `PROJECT_DOCUMENTATION.md` (architecture)
  and this file (status, work log, last-updated date).
- Validate before committing: `terraform validate` in `terraform/` and
  `ansible-playbook --syntax-check` in `ansible/`.
  created `group_vars/all.yml`, ran both playbooks, and verified the app
  end-to-end. Afterwards ran `terraform destroy` to stop billing. Earlier
  drafts of the docs had contained credentials; they were removed from the repo
  root and the current copies were checked to be free of credential values.