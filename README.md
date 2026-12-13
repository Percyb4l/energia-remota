# Energia remota

Small remote-energy market: generators publish plant offers, consumers contract energy, and three panels (generator, consumer, admin) show the result.

## Team

- Jhonnier Andres Becerra
- Juan Pablo Montealegre
- Andres Fernando Barbosa
- Freddy Alexander Melo Buitrago
- Angie Valencia Quenan
- Yoselin Natalia Cardona Serna

## Run the CLI demo

```bash
python -m energia_remota
```

## Run the HTTP API

```bash
set PYTHONPATH=src
python -m energia_remota.api
```

Endpoints:

- `GET /health`
- `GET /version`
- `GET /catalogo`
- `POST /comando` with body `{"comando":"publicar;Sol del Valle;Granja Jamundi;solar;500;280"}`

## Tests

```bash
pip install -r requirements.txt
pytest
```

Minimum coverage: 60%.

## Deployment strategy

We use **rolling deployment**. Full explanation (required for the final submission):

👉 [DEPLOYMENT_STRATEGY.md](./DEPLOYMENT_STRATEGY.md)

Video speaking notes:

👉 [VIDEO_SCRIPT.md](./VIDEO_SCRIPT.md)

## DevOps pipeline (CI → CD)

On every push/PR:

1. `pytest` + coverage
2. SonarCloud analysis

On every push to `main` after CI is green:

3. Build Docker image
4. Push image to GitHub Container Registry (`ghcr.io`)
5. Rolling deploy: update `energia-1`, health-check, then update `energia-2`

Workflow file: `.github/workflows/ci-cd.yml`

### Local rolling deploy (Windows)

```powershell
docker build -t ghcr.io/percyb4l/energia-remota:demo .
$env:IMAGE = "ghcr.io/percyb4l/energia-remota:demo"
$env:APP_VERSION = "demo"
./scripts/rolling-deploy.ps1
```

Then open:

- http://127.0.0.1:8081/version
- http://127.0.0.1:8082/version

## Repository

https://github.com/Percyb4l/energia-remota
