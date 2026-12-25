#!/usr/bin/env bash
# Instala lo que usa este repo (ver README.md):
# - ffmpeg (apt): convierte SVG a PNG (librsvg), mezcla audio y arma los MP4.
# - Piper (texto a voz local, sin sudo) + la voz es_MX-claude-high (Apache-2.0),
#   en ~/.local/share/piper (o $PIPER_DIR). Versiones fijas y verificadas por sha256.
set -euo pipefail

PIPER_DIR="${PIPER_DIR:-$HOME/.local/share/piper}"
PIPER_URL="https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_linux_x86_64.tar.gz"
PIPER_SHA="a50cb45f355b7af1f6d758c1b360717877ba0a398cc8cbe6d2a7a3a26e225992"
VOZ="es_MX-claude-high"
VOZ_URL="https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/es/es_MX/claude/high"
VOZ_SHA="3ef40a71ea63852cd8ab7e6fa7d2ecdcfa67a0b47c9c48e3f10e02ee02083ea0"

if dpkg -s ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg: ya instalado"
else
  echo "ffmpeg: instalando con apt"
  sudo apt-get update
  sudo apt-get install -y ffmpeg
fi

if [ -x "$PIPER_DIR/piper/piper" ]; then
  echo "piper: ya instalado en $PIPER_DIR"
else
  echo "piper: descargando"
  tmp=$(mktemp -d)
  curl -sSL -o "$tmp/piper.tar.gz" "$PIPER_URL"
  echo "$PIPER_SHA  $tmp/piper.tar.gz" | sha256sum -c --quiet
  mkdir -p "$PIPER_DIR"
  tar -xzf "$tmp/piper.tar.gz" -C "$PIPER_DIR"
  rm -rf "$tmp"
fi

if [ -f "$PIPER_DIR/voces/$VOZ.onnx" ]; then
  echo "voz $VOZ: ya descargada"
else
  echo "voz $VOZ: descargando (63 MB)"
  mkdir -p "$PIPER_DIR/voces"
  curl -sSL -o "$PIPER_DIR/voces/$VOZ.onnx.part" "$VOZ_URL/$VOZ.onnx"
  echo "$VOZ_SHA  $PIPER_DIR/voces/$VOZ.onnx.part" | sha256sum -c --quiet
  mv "$PIPER_DIR/voces/$VOZ.onnx.part" "$PIPER_DIR/voces/$VOZ.onnx"
  curl -sSL -o "$PIPER_DIR/voces/$VOZ.onnx.json" "$VOZ_URL/$VOZ.onnx.json"
fi
