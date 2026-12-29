#!/usr/bin/env bash
# Installs what the pipeline needs (Debian/Ubuntu). Usage: bash setup.sh
set -e
cd "$(dirname "$0")"
S=""; [ "$(id -u)" = 0 ] || S=sudo
$S apt-get update -qq || true
$S apt-get install -y -qq ffmpeg fonts-noto-core fonts-freefont-ttf espeak-ng python3-venv >/dev/null
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
echo "ready: .venv/bin/python build.py projects/balfour-181"
