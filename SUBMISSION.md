# Final project submission checklist

## 1. Written explanation (English)

File in the repository: [DEPLOYMENT_STRATEGY.md](./DEPLOYMENT_STRATEGY.md)

- Selected strategy: **Rolling deployment**
- Why it fits Energia Remota
- Comparison with blue-green and canary
- Full CI → CD flow

## 2. Git repository URL

https://github.com/Percyb4l/energia-remota

Pipeline configuration:

- `.github/workflows/ci-cd.yml`
- `Dockerfile`
- `docker-compose.yml`
- `scripts/rolling-deploy.sh`
- `scripts/rolling-deploy.ps1`

## 3. Team members

- Jhonnier Andres Becerra
- Juan Pablo Montealegre
- Andres Fernando Barbosa
- Freddy Alexander Melo Buitrago
- Angie Valencia Quenan
- Yoselin Natalia Cardona Serna

## 4. Video (max 15 minutes)

Use the speaking notes in [VIDEO_SCRIPT.md](./VIDEO_SCRIPT.md).

Must show:

1. Selected strategy + reasoning
2. CI green (tests + SonarCloud)
3. Image build/push
4. Rolling deploy live (ports 8081 and 8082)
5. All team member names
6. Repository URL

## Before recording

1. Push these changes to `main` on GitHub.
2. Confirm Actions is green: quality → build → rolling deploy.
3. Start Docker Desktop.
4. Optionally run a local rolling deploy for a clearer screen recording.
