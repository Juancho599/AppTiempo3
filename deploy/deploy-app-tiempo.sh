#!/usr/bin/env bash
# Se instala en /usr/local/bin/deploy-app-tiempo y lo ejecuta Jenkins vía sudo.
# Uso: deploy-app-tiempo <archivo.tar> <tag>
set -euo pipefail

TAR="${1:?Uso: deploy-app-tiempo <archivo.tar> <tag>}"
TAG="${2:?Falta el tag de la imagen}"
IMAGE="localhost/app-tiempo"
SERVICE="app-tiempo"
HEALTH_URL="http://127.0.0.1:5000/health"

[[ "$TAG" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "Tag inválido" >&2; exit 2; }

# Guardar la versión actual para poder volver atrás
if podman image exists "${IMAGE}:latest"; then
    podman tag "${IMAGE}:latest" "${IMAGE}:previous"
fi

podman load -i "$TAR"
podman tag "${IMAGE}:${TAG}" "${IMAGE}:latest"
systemctl restart "$SERVICE"

# Validación: hasta 30 s esperando que /health responda
for _ in $(seq 1 15); do
    if curl -fsS "$HEALTH_URL" > /dev/null; then
        echo "Deploy OK: ${IMAGE}:${TAG}"
        rm -f "$TAR"
        exit 0
    fi
    sleep 2
done

echo "El health check falló." >&2
if podman image exists "${IMAGE}:previous"; then
    podman tag "${IMAGE}:previous" "${IMAGE}:latest"
    systemctl restart "$SERVICE"
    echo "Rollback a la versión anterior realizado." >&2
fi
exit 1
