# Multi-Stack Voting Application

This repository hosts a multi-stack voting application composed of several
services, each implemented in a different language. It is a practice project
for containerization, orchestration, and running a distributed set of services,
both individually and as part of a unified system.

## Application overview

- **Vote (Python)**: a Flask web application where users vote between two options
- **Redis**: an in-memory queue that collects incoming votes
- **Worker (.NET)**: consumes votes from Redis and persists them to the database
- **Postgres**: stores votes for long-term persistence
- **Result (Node.js)**: a web application that displays the vote counts in real time

The setup is intentionally diverse rather than production-ready. It is meant to
provide hands-on experience with multiple runtimes (Python, Node.js, .NET),
stateful services (Redis, Postgres), Docker, and Docker Compose.

## Running each component locally (without Docker)

### Vote (Python)

Requires Python 3.15 (the version used by the Docker image).

```bash
cd vote
pip install -r requirements.txt
PORT=8000 python app.py
```

The vote interface is then available at http://localhost:8000. The app listens
on port 80 unless `PORT` is set; on Linux, ports below 1024 normally require
root.

### Redis

Install Redis (https://redis.io/docs/getting-started/) and start it:

```bash
redis-server
```

Redis will be available at `localhost:6379`.

### Worker (.NET)

Requires the .NET 10 SDK (the version used by the Docker image).

```bash
cd worker
dotnet restore
dotnet run
```

The worker connects to Redis and Postgres when they are available.

### Postgres

Install Postgres (https://www.postgresql.org/download/) and start it. On most
systems it runs as a service once installed. It listens on `localhost:5432`
with the default credentials `postgres`/`postgres`.

### Result (Node.js)

Requires Node.js 26 (the version used by the Docker image).

```bash
cd result
npm install
node server.js
```

The results interface is then available at http://localhost:4000.

Note that to get the full system working end-to-end, each component must be
running and the connection settings (environment variables) must point to the
correct services.

## Running the entire stack in Docker

### Individual services

Build and run each service separately if needed:

```bash
docker build -t myorg/vote:latest ./vote
docker run --name vote -p 8080:80 myorg/vote:latest    # http://localhost:8080

docker run --name redis -p 6379:6379 redis:alpine

docker build -t myorg/worker:latest ./worker
docker run --name worker myorg/worker:latest

docker run --name db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:18-alpine

docker build -t myorg/result:latest ./result
docker run --name result -p 8081:80 myorg/result:latest  # http://localhost:8081
```

### Docker Compose

Create a `.env` file next to `docker-compose.yml` containing one line,
`DB_PASSWORD=`, followed by a password of your choice (letters and digits
only). Compose will not start without it. Do not commit the file. To change the
password later, run `docker compose down -v` first.

From the project root:

```bash
docker compose up
```

This pulls the prebuilt `soa369/vote`, `soa369/result` and `soa369/worker`
images and runs them, together with Redis and Postgres from their official
images. Networks, volumes and environment variables are set up so all services
can communicate. To run your own code instead, uncomment the `build:` lines in
`docker-compose.yml`, indent them to line up with `image:`, and start with
`docker compose up --build`.

Vote at http://localhost:8080 and view results at http://localhost:8081.

## Platform notes (arm64 vs amd64)

On arm64 machines (e.g. Apple Silicon), images or dependencies that assume
amd64 may cause issues. You can build for a specific platform with buildx:

```bash
docker buildx build --platform linux/amd64 -t myorg/worker:latest ./worker
```

## Deployment on AWS

This project was also deployed across three EC2 instances (frontend, backend,
database) using Terraform and Ansible. See `PROJECT_DOCUMENTATION.md` for the
architecture and rebuild instructions, and `PROJECT_STATE.md` for the current
project status.