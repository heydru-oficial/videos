#!/usr/bin/env bash
# Instala los paquetes del sistema que usa este repo (ver README.md).
# ffmpeg: convierte SVG a PNG (librsvg) y arma los MP4.
# sox: requerido por el modo de voz de Claude Code (/voice).
set -euo pipefail

PAQUETES=(ffmpeg sox)
FALTAN=()
for p in "${PAQUETES[@]}"; do
  dpkg -s "$p" >/dev/null 2>&1 || FALTAN+=("$p")
done

if [ ${#FALTAN[@]} -eq 0 ]; then
  echo "Todo instalado: ${PAQUETES[*]}"
  exit 0
fi

echo "Instalando: ${FALTAN[*]}"
sudo apt-get update
sudo apt-get install -y "${FALTAN[@]}"
