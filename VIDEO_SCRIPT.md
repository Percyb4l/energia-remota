# Final project video script (English)

**Max length:** 15 minutes  
**Language:** English  
**Order of speakers:** Jhonnier → Juan Pablo → Andres → Angie → Freddy → Yoselin  
**Before recording, open:** repository, Actions (green run), SonarCloud, Docker Desktop, two browser tabs on `http://127.0.0.1:8081/version` and `http://127.0.0.1:8082/version`.

**Repository:** https://github.com/Percyb4l/energia-remota  
**Pipeline:** https://github.com/Percyb4l/energia-remota/actions

---

## 1. Jhonnier Andres Becerra (~3 minutes)

**Screen:** app demo → `DEPLOYMENT_STRATEGY.md` → Actions overview

Hello. We are the Energia Remota team, and this is our final project submission. Our application is a small remote-energy market. Generators publish offers with plant, source, available kilowatt hours, and price. Consumers compare the catalog and sign contracts. The system updates generator, consumer, and administrator panels.

For this final delivery we chose a **rolling deployment** strategy. That means we update one running instance at a time. While one container is replaced, the other instance keeps serving requests. We selected rolling because Energia Remota is a lightweight academic service. Blue-green would require two full environments and higher cost. Canary would require traffic splitting and advanced monitoring we do not need. Rolling gives us low downtime, simple operations, and a clear demo.

I will show the full DevOps pipeline later. First, here is the application running.

*(Run `python -m energia_remota` or open `/health`.)*

---

## 2. Juan Pablo Montealegre (~2 minutes)

**Screen:** `.github/workflows/ci-cd.yml` → green Actions run

Hello. I am Juan Pablo Montealegre. I will explain Continuous Integration. Every push and every pull request triggers GitHub Actions. The first job installs Python dependencies, runs pytest, and enforces at least 60 percent coverage. Then SonarCloud analyzes coverage, complexity, duplication, technical debt, and code smells.

Only when this quality job is green can the pipeline continue to build and deploy on the main branch. That gate protects production from broken code. My unit test is in `tests/test_juan_pablo.py`, and it is part of the suite that must pass before deployment.

---

## 3. Andres Fernando Barbosa (~2 minutes)

**Screen:** `Dockerfile` → GitHub Packages / GHCR tags

Hello. I am Andres Fernando Barbosa. After CI succeeds on main, the pipeline builds a Docker image and pushes it to GitHub Container Registry. We tag the image with the commit SHA and also with `latest`. The image contains our Python API, health endpoint, and market logic.

This step is Continuous Delivery preparation: every successful main commit produces a deployable artifact. The rolling deploy never builds from a dirty local machine; it always pulls the image that CI already validated.

---

## 4. Angie Valencia Quenan (~2.5 minutes)

**Screen:** live rolling deploy in terminal

Hello. I am Angie Valencia Quenan. Now we demonstrate the rolling deployment in action. We run two instances: `energia-1` on port 8081 and `energia-2` on port 8082.

*(Run: `$env:IMAGE="ghcr.io/percyb4l/energia-remota:latest"; $env:APP_VERSION="<sha>"; ./scripts/rolling-deploy.ps1`)*

Watch the sequence. First we update `energia-1`, wait until `/health` returns OK, then update `energia-2`. During step one, instance two remains available. At the end, both `/version` endpoints report the same new version. That is rolling deployment: gradual replacement with health checks, not a full outage.

---

## 5. Freddy Alexander Melo Buitrago (~2 minutes)

**Screen:** Actions deploy job logs → curl smoke tests

Hello. I am Freddy Alexander Melo Buitrago. In GitHub Actions you can see the same rolling job. After the image is pushed, the deploy job pulls it, updates each instance, verifies `/version`, and runs a smoke test: it publishes an offer and reads the catalog. If any health check fails, that instance is not considered ready and the deployment stops for investigation.

This proves the pipeline works from CI to deployment, not only as unit tests.

---

## 6. Yoselin Natalia Cardona Serna (~1.5 minutes)

**Screen:** `PARTICIPANTES.txt` → repository home

Hello. I am Yoselin Natalia Cardona Serna. I contributed my unit test and I am part of this final delivery. To close, here are all team members who participated:

- Jhonnier Andres Becerra  
- Juan Pablo Montealegre  
- Andres Fernando Barbosa  
- Freddy Alexander Melo Buitrago  
- Angie Valencia Quenan  
- and me, Yoselin Natalia Cardona Serna  

Our repository URL is https://github.com/Percyb4l/energia-remota. There you will find the application code, the CI/CD workflow, Docker configuration, and the rolling deployment scripts. Thank you.

---

## Recording checklist

- [ ] Cameras on; speak slowly in English  
- [ ] Show green Actions run (quality → build → rolling deploy)  
- [ ] Show SonarCloud project briefly  
- [ ] Show live rolling update of both ports  
- [ ] Mention repository URL and all six names  
- [ ] Keep total video under 15 minutes  
