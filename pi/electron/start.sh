#!/bin/bash
# Started by the desktop session (~/.config/autostart/lamp-ai-screen.desktop).
# Waits for the brain web UI, then opens it full screen in Electron (Chromium as fallback).
cd "$(dirname "$0")"
URL="${LAMP_UI_URL:-http://127.0.0.1:8080/screen/?kiosk=1}"
for _ in $(seq 1 60); do
  curl -fs -o /dev/null "$URL" && break
  sleep 2
done
export ELECTRON_OZONE_PLATFORM_HINT=auto
if [ -x ./node_modules/.bin/electron ]; then
  exec ./node_modules/.bin/electron . --no-sandbox
fi
for b in chromium chromium-browser; do
  command -v "$b" >/dev/null && exec "$b" --kiosk --noerrdialogs --disable-infobars --ozone-platform-hint=auto "$URL"
done
echo "Neither Electron nor Chromium found" >&2
exit 1
