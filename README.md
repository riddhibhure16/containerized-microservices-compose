# Containerized Microservices with Docker Compose

A multi-container microservices demo built to practice Docker, Linux and
GitHub Actions — based on the container work in my projects. Honest scope:
this is a learning/demo reference implementation, not a production system.

## Architecture

```mermaid
flowchart LR
  User --> Nginx[Nginx reverse proxy :8088]
  Nginx --> Web[Web service :8080]
  Nginx -->|/api/| API[API service :8000]
  Web --> API
  API -->|LPUSH jobs| Redis[(Redis queue/cache)]
  Worker[Worker] -->|BRPOP jobs| Redis
```

| Service | Tech | Role |
|---|---|---|
| nginx | Nginx Alpine | Reverse proxy, single entry point |
| web | Python stdlib | UI, proxies API |
| api | Python stdlib + raw Redis RESP | Jobs API, health/info |
| worker | Python stdlib | Background job processor |
| redis | Redis 7 Alpine | Queue/cache, AOF persistence volume |

Each app service has its own multi-stage, non-root Dockerfile with a
HEALTHCHECK. Compose adds frontend/backend networks, named volumes,
`depends_on` health conditions, env vars and CPU/memory limits.

## Run it

```bash
docker compose up --build
# open http://localhost:8088
curl http://localhost:8088/api/info
curl -X POST http://localhost:8088/api/jobs -H 'Content-Type: application/json' -d '{"task":"demo"}'
docker compose logs -f worker
docker compose down        # add -v to delete volumes
```

## Linux / Docker commands used

```bash
docker build -t api ./services/api
docker images && docker ps -a
docker compose config          # validate compose file
docker compose up -d --build
docker compose logs -f api worker
docker exec -it <redis-container> redis-cli ping
docker stats
docker compose down -v
```

## Tests & CI

```bash
python -m unittest discover -s tests -v
```

GitHub Actions (`.github/workflows/ci.yml`) runs unit tests, validates the
compose file, builds every image, and gates on a Trivy HIGH/CRITICAL scan.

## What I learned

- Splitting one app into services with clear network boundaries
- Healthchecks + `depends_on: condition: service_healthy` ordering
- Non-root, multi-stage images and `.dockerignore` hygiene
- Redis as a simple job queue (LPUSH/BRPOP) without heavy dependencies
- Resource limits and named volumes in Compose

## Troubleshooting

- **Port busy:** change `8088:80` in `docker-compose.yml`.
- **Service unhealthy:** `docker compose ps`, then `docker compose logs <service>`.
- **Worker idle:** queue a job with the POST above; watch worker logs.
- **Stale images:** `docker compose build --no-cache`.

## Author

Riddhi Bhure — AWS Cloud Engineer. GitHub: github.com/riddhibhure16
