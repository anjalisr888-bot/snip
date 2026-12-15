# SNIP — URL shortener with click analytics

SNIP is a Python/FastAPI service backed by PostgreSQL. It generates compact links, supports custom aliases and expiry, records clicks, and exposes analytics.

## Architecture

```mermaid
flowchart LR
    U[Client / Swagger UI] --> R[Token bucket middleware]
    R --> A[FastAPI endpoints]
    A --> S[Shorten / stats]
    A --> D[Redirect]
    S --> P[(PostgreSQL)]
    D --> C[In-memory LRU cache]
    C -->|Cache miss| P
    D -->|Record click| P
    D -->|302 redirect| T[Destination URL]
```

## Features
- Base62 encoding of database sequence IDs; insertion retries if a custom alias already occupies a generated code.
- Custom aliases, validation and duplicate detection.
- Optional expiry from 1 to 365 days.
- Click totals, daily counts and top referrers.
- Custom hash-map/doubly-linked-list LRU cache.
- Per-IP token bucket rate limiting.
- Docker Compose and GitHub Actions CI.

## Quick start

Requires Docker with Compose.

```bash
docker compose up -d --build --wait
```

Open http://localhost:8000 for the SNIP homepage, or http://localhost:8000/docs for Swagger. PostgreSQL initializes from schema.sql on a fresh volume.

```bash
curl -X POST http://localhost:8000/shorten -H 'Content-Type: application/json' -d '{"url":"https://example.com","alias":"demo-link","expires_in_days":7}'
curl -i http://localhost:8000/demo-link
curl http://localhost:8000/stats/demo-link
```

Use a different alias if demo-link already exists.

## Web interface

- `/` — create short links, copy them, and look up analytics.
- `/dashboard/{short_code}` — live click totals, daily bar chart, traffic-source chart, refresh and copy controls.
- Light/dark theme is saved in the browser. No frontend framework or external chart CDN is required.
- `/stats/{short_code}` remains the JSON API.

## API

| Method | Route | Behavior |
|---|---|---|
| POST | /shorten | Create link; returns short_code |
| GET | /{short_code} | 302 redirect; 404 missing; 410 expired |
| GET | /stats/{short_code} | Click analytics |

Invalid inputs return 422, duplicate aliases 409, and rate-limited requests 429 with Retry-After.

## Local development and tests

```bash
docker compose up -d --wait db
python -m pip install -r requirements.txt
python -m pytest -q
uvicorn app.main:app --reload
```

The local database defaults to postgresql://postgres:pass@localhost:5432/snip. Set DATABASE_URL for other environments. Do not use the example password in production.

## Design decisions

| Decision | Rationale and trade-off |
|---|---|
| Base62 sequence IDs | Compact, deterministic codes; predictable rather than secret. Unique constraint protects against collisions with aliases. |
| PostgreSQL | Durable storage and relational click aggregation; every redirect still writes to the database. |
| LRU cache (1000 entries) | Fast repeated lookups with bounded memory; cache is process-local and not synchronized across replicas. |
| Token bucket | Allows bursts of 100 and refills at 50 requests/sec per IP; state is process-local, and proxy IP handling needs review before public use. |
| 302 redirects | Avoids permanent redirect caching assumptions; analytics count requests, not unique humans. |
| Docker Compose | Reproducible local setup; production requires managed secrets and database backups. |

## Benchmark

Previously reported local Locust run: 20 users, 30 seconds, redirect endpoint only.

| Setup | Requests/s | Median | p95 |
|---|---:|---:|---:|
| Without cache | 111 | 87 ms | 150 ms |
| With LRU cache | 194 | 35 ms | 58 ms |

Median latency improved about 2.5x and throughput about 75%. These are existing README measurements, not a newly executed benchmark.

## CI and deployment

GitHub Actions starts PostgreSQL, installs dependencies, runs pytest, builds the application container and checks the HTTP docs endpoint. See [deployment instructions](DEPLOYMENT.md) for a suggested hosted setup.

## Limitations and roadmap

- Analytics dashboards are public, like the existing stats API; do not share sensitive links.
- Custom aliases are limited to 3–20 characters to match the database schema.
- Analytics endpoints are public; add access controls if analytics should be private.
- Rate limiter and cache are not shared across processes. Review proxy trust, abuse prevention, privacy and HTTPS before public launch.
- Live deployment and CI status must be verified; no live URL is claimed.

- ## Copyright and Usage

Copyright © 2026 Anjali. All rights reserved.

SNIP is a personal software development and portfolio project developed for educational and professional purposes.

This repository is publicly available for viewing and evaluation. Unauthorized reproduction, redistribution, or presentation of this project as one's own work is not permitted.

Please contact the author for permission to reuse or distribute the source code.
