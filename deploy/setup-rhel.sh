#!/usr/bin/env bash
# Preparación ÚNICA del servidor RHEL. Ejecutar como root desde la carpeta deploy/:
#   sudo ./setup-rhel.sh
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"

dnf install -y podman curl

# Usuario de despliegue (Jenkins se conecta por SSH con este usuario)
id deploy &>/dev/null || useradd -m deploy
install -d -m 700 -o deploy -g deploy /home/deploy/.ssh
touch /home/deploy/.ssh/authorized_keys
chmod 600 /home/deploy/.ssh/authorized_keys
chown deploy:deploy /home/deploy/.ssh/authorized_keys

# Script de despliegue y servicio
install -m 755 "$DIR/deploy-app-tiempo.sh" /usr/local/bin/deploy-app-tiempo
install -m 644 "$DIR/app-tiempo.service" /etc/systemd/system/app-tiempo.service

# Archivo con la API key (no se pisa si ya existe)
if [[ ! -f /etc/app-tiempo.env ]]; then
    echo "API_KEY=PEGAR_AQUI_TU_API_KEY" > /etc/app-tiempo.env
fi
chmod 600 /etc/app-tiempo.env

# sudo mínimo: el usuario deploy solo puede ejecutar el script de despliegue
echo "deploy ALL=(root) NOPASSWD: /usr/local/bin/deploy-app-tiempo" > /etc/sudoers.d/deploy-app-tiempo
chmod 440 /etc/sudoers.d/deploy-app-tiempo
visudo -cf /etc/sudoers.d/deploy-app-tiempo

# Firewall
firewall-cmd --permanent --add-port=5000/tcp
firewall-cmd --reload

systemctl daemon-reload
systemctl enable app-tiempo

cat <<MSG

Listo. Pendiente:
  1. Editar /etc/app-tiempo.env y poner tu API key real.
  2. Pegar la clave pública SSH de Jenkins en /home/deploy/.ssh/authorized_keys
  3. Correr el pipeline: el primer deploy carga la imagen y arranca el servicio.
MSG
