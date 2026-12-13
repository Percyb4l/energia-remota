# Deployment Strategy — Energia Remota

## Selected strategy: Rolling Deployment

Our team chose a **rolling deployment** strategy for Energia Remota.

In a rolling deployment, the new application version replaces the old one **one instance at a time**. While one container is being updated, the other instances keep serving traffic. After the new instance passes a health check, the next instance is updated.

```text
Before:   [v1 energia-1]  [v1 energia-2]   ← both healthy
Step 1:   [v2 energia-1]  [v1 energia-2]   ← only energia-1 updated
Step 2:   [v2 energia-1]  [v2 energia-2]   ← both on the new version
```

## Why rolling is the best choice for this application

Energia Remota is a small academic energy-market service (CLI + lightweight HTTP API). It is not a high-traffic production platform with millions of users. For that profile, rolling deployment is the best fit because:

1. **Enough availability for our needs**  
   With two instances, users (or the demo) can still call `/health`, `/version`, and `/catalogo` while one container is replaced.

2. **Lower cost than blue-green**  
   Blue-green needs two full environments at the same time. That doubles infrastructure cost. Our project does not need that extra capacity.

3. **Simpler than canary**  
   Canary deployments need progressive traffic percentages and strong monitoring/metrics to decide whether to continue. That complexity is unnecessary for a course project with a small user base.

4. **Matches our container workflow**  
   We already package the app as a Docker image. Rolling updates map naturally to “pull image → replace container → wait for health → repeat”.

5. **Safe enough with CI gates**  
   No image is deployed unless unit tests, coverage (≥ 60%), and SonarCloud analysis succeed. The health check after each instance update adds a second safety net.

## Alternatives we considered

| Strategy   | Why we did not choose it for this project                                      |
|------------|---------------------------------------------------------------------------------|
| Blue-green | Excellent instant rollback, but requires duplicate environments we do not need. |
| Canary     | Best for large production risk reduction, but needs traffic splitting/metrics.  |
| Recreate   | Stops everything first; causes downtime during the demo.                        |

## End-to-end DevOps pipeline

```text
Push / Pull Request
        │
        ▼
┌───────────────────────┐
│ 1. Continuous Integration │
│  - pytest + coverage      │
│  - SonarCloud analysis    │
└───────────┬───────────┘
            │ only on main after CI is green
            ▼
┌───────────────────────┐
│ 2. Build & publish        │
│  - Docker image           │
│  - Push to GHCR           │
│  - tags: SHA + latest     │
└───────────┬───────────┘
            │
            ▼
┌───────────────────────┐
│ 3. Rolling deployment     │
│  - update energia-1       │
│  - health check           │
│  - update energia-2       │
│  - verify /version        │
└───────────────────────┘
```

### Key files

- `.github/workflows/ci-cd.yml` — full CI/CD pipeline
- `Dockerfile` — application image
- `docker-compose.yml` — local two-instance topology
- `scripts/rolling-deploy.sh` / `scripts/rolling-deploy.ps1` — rolling update scripts
- `src/energia_remota/api.py` — HTTP API used for health checks and live demo

## How to demonstrate the deployment locally

```bash
# Build a local image
docker build -t ghcr.io/percyb4l/energia-remota:demo .

# Rolling deploy (PowerShell on Windows)
$env:IMAGE = "ghcr.io/percyb4l/energia-remota:demo"
$env:APP_VERSION = "demo"
./scripts/rolling-deploy.ps1

# Verify
curl http://127.0.0.1:8081/version
curl http://127.0.0.1:8082/version
```

## Repository

- GitHub: https://github.com/Percyb4l/energia-remota
- Actions: https://github.com/Percyb4l/energia-remota/actions

## Team members

- Jhonnier Andres Becerra
- Juan Pablo Montealegre
- Andres Fernando Barbosa
- Freddy Alexander Melo Buitrago
- Angie Valencia Quenan
- Yoselin Natalia Cardona Serna
