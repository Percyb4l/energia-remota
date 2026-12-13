#!/usr/bin/env bash
# Rolling deployment: replace one healthy instance at a time (start-first style).
set -euo pipefail

IMAGE="${IMAGE:-ghcr.io/percyb4l/energia-remota:latest}"
APP_VERSION="${APP_VERSION:-latest}"
INSTANCES=("energia-1:8081" "energia-2:8082")
WAIT_SECONDS="${WAIT_SECONDS:-30}"

wait_healthy() {
  local port="$1"
  local name="$2"
  local i
  for ((i = 1; i <= WAIT_SECONDS; i++)); do
    if curl -fsS "http://127.0.0.1:${port}/health" >/dev/null 2>&1; then
      echo "[ok] ${name} is healthy on :${port}"
      return 0
    fi
    sleep 1
  done
  echo "[error] ${name} failed health check on :${port}" >&2
  return 1
}

echo "=== Rolling deployment ==="
echo "Image:   ${IMAGE}"
echo "Version: ${APP_VERSION}"
echo

# Prefer registry image when available; otherwise use the local build (e.g. :demo).
if docker pull "${IMAGE}"; then
  echo "[ok] Pulled image from registry"
elif docker image inspect "${IMAGE}" >/dev/null 2>&1; then
  echo "[ok] Using local image (registry pull skipped/denied)"
else
  echo "[error] Image '${IMAGE}' is not local and could not be pulled. Run docker build first." >&2
  exit 1
fi
echo

for entry in "${INSTANCES[@]}"; do
  name="${entry%%:*}"
  port="${entry##*:}"
  echo "--- Updating ${name} (port ${port}) ---"

  docker rm -f "${name}" >/dev/null 2>&1 || true

  docker run -d \
    --name "${name}" \
    -e APP_VERSION="${APP_VERSION}" \
    -e INSTANCE_ID="${name}" \
    -e PORT=8080 \
    -p "${port}:8080" \
    --restart unless-stopped \
    "${IMAGE}"

  wait_healthy "${port}" "${name}"
  curl -fsS "http://127.0.0.1:${port}/version"
  echo
  echo
done

echo "=== Rolling deployment finished ==="
echo "Both instances serve traffic. Check versions:"
curl -fsS http://127.0.0.1:8081/version; echo
curl -fsS http://127.0.0.1:8082/version; echo
