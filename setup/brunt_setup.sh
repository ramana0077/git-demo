#!/bin/bash
# Prepare a fresh cloud session for the Brunt Films studio. Safe to run more than once: bash setup/brunt_setup.sh
set -e
REPO="$(cd "$(dirname "$0")/.." && pwd)"
python3 -m pip install --quiet --disable-pip-version-check --root-user-action=ignore \
  google-api-python-client==2.202.0 google-auth==2.63.1 numpy Pillow requests
echo "✓ python packages"
command -v uv >/dev/null || python3 -m pip install --quiet --disable-pip-version-check --root-user-action=ignore uv
echo "✓ uv (runs the Jarvislabs CLI and GPU scripts)"
command -v ffmpeg >/dev/null && echo "✓ ffmpeg" || echo "• ffmpeg missing: apt-get install -y ffmpeg"
[ -f "$REPO/youtube/token_brunt.json" ] || echo "• YouTube: not signed in yet in this session: say 'sign in Brunt'"
echo "BRUNT_SETUP_DONE"
