#!/usr/bin/env bash
# Lamp-AI installer for Raspberry Pi OS 64-bit (Bookworm / Trixie).
#   sudo ./install.sh                       # install / update everything
#   sudo PARENT_PASSWORD=xxx ./install.sh   # choose the parent password on first install
#   sudo SKIP_ELECTRON=1 ./install.sh       # skip the Electron download (uses Chromium kiosk)
# Re-running only updates code; config, secrets and data are kept.
set -euo pipefail

MEDIAMTX_VERSION="${MEDIAMTX_VERSION:-v1.9.3}"
RUN_USER="${SUDO_USER:-pi}"
RUN_HOME="$(getent passwd "$RUN_USER" | cut -d: -f6)"
SRC="$(cd "$(dirname "$0")" && pwd)"
APP=/opt/lamp-ai
ETC=/etc/lamp-ai
DATA=/var/lib/lamp-ai
MODELS=$APP/models
MTX=/opt/mediamtx

[ "$(id -u)" -eq 0 ] || { echo "Hãy chạy: sudo $0"; exit 1; }
[ "$(uname -m)" = aarch64 ] || { echo "Cần Raspberry Pi OS 64-bit (aarch64)"; exit 1; }
step() { echo; echo "==> $*"; }
dl() {  # dl URL FILE  (skip if already downloaded)
  [ -s "$2" ] && return 0
  curl -fL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"
}

step "Dừng dịch vụ cũ / bản chạy thử"
if [ -x "$RUN_HOME/lamp-test/ctl.sh" ]; then sudo -u "$RUN_USER" "$RUN_HOME/lamp-test/ctl.sh" stop || true; fi
systemctl stop lamp-camera lamp-brain 2>/dev/null || true

step "Cài gói hệ thống"
apt-get update
apt-get install -y python3-venv python3-picamera2 python3-numpy ffmpeg curl unzip espeak-ng alsa-utils nodejs npm

step "Copy ứng dụng vào $APP"
install -d "$APP" "$MODELS" "$APP/electron"
rm -rf "$APP/lamp_ai" "$APP/web" "$APP/hooks"
cp -r "$SRC/lamp_ai" "$SRC/hooks" "$SRC/media" "$SRC/scripts" "$APP/"
install -d "$APP/web"
cp -r "$SRC/web/screen" "$SRC/web/fonts" "$APP/web/"
if [ "${INSTALL_LEGACY_PARENT:-0}" = 1 ]; then
  cp -r "$SRC/web/parent" "$APP/web/"
fi
cp "$SRC/electron/package.json" "$SRC/electron/main.js" "$SRC/electron/start.sh" "$APP/electron/"
find "$APP/lamp_ai" -name '__pycache__' -prune -exec rm -rf {} +
chmod 755 "$APP/hooks/viewer_hook.py" "$APP/electron/start.sh"

step "Python venv + thư viện"
[ -x "$APP/venv/bin/python" ] || python3 -m venv --system-site-packages "$APP/venv"
"$APP/venv/bin/pip" install -q --disable-pip-version-check --upgrade aiohttp anthropic pyserial vosk ai-edge-litert piper-tts onnxruntime webrtcvad-wheels==2.0.14.post1

step "Model AI (tư thế, điện thoại, giọng nói tiếng Việt)"
[ -s "$MODELS/movenet_lightning_int8.tflite" ] || cp "$RUN_HOME/lamp-test/models/movenet_lightning_int8.tflite" "$MODELS/" 2>/dev/null || true
dl "https://tfhub.dev/google/lite-model/movenet/singlepose/lightning/tflite/int8/4?lite-format=tflite" \
   "$MODELS/movenet_lightning_int8.tflite"
PHONE_MODEL="$MODELS/efficientdet_lite0_int8.tflite"
PHONE_MODEL_SHA256=2e04c53bfeac0ac2a30c057c7e2a777594ce39baaac35a92f74fb1e8c4fc4e0b
# Older units used a MediaPipe export with raw tensors. Replace it with the Raspberry Pi export.
if ! printf '%s  %s\n' "$PHONE_MODEL_SHA256" "$PHONE_MODEL" | sha256sum --check --status; then
  curl -fL --retry 3 \
    "https://storage.googleapis.com/download.tensorflow.org/models/tflite/task_library/object_detection/rpi/lite-model_efficientdet_lite0_detection_metadata_1.tflite" \
    -o "$PHONE_MODEL.part"
  printf '%s  %s\n' "$PHONE_MODEL_SHA256" "$PHONE_MODEL.part" | sha256sum --check --status
  mv -f "$PHONE_MODEL.part" "$PHONE_MODEL"
fi
YOLO_MODEL="$MODELS/yolo11n.onnx"
YOLO_SHA256=634279b40c07c6391472c51ad45b81ebc48706a9a1fe72dd3396322acd0c053b
if ! printf '%s  %s\n' "$YOLO_SHA256" "$YOLO_MODEL" | sha256sum --check --status; then
  curl -fL --retry 3 https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.onnx -o "$YOLO_MODEL.part"
  printf '%s  %s\n' "$YOLO_SHA256" "$YOLO_MODEL.part" | sha256sum --check --status
  mv -f "$YOLO_MODEL.part" "$YOLO_MODEL"
fi
if [ ! -d "$MODELS/vosk-model-small-vn-0.4" ]; then
  dl "https://alphacephei.com/vosk/models/vosk-model-small-vn-0.4.zip" "$MODELS/vosk-vn.zip"
  unzip -q -o "$MODELS/vosk-vn.zip" -d "$MODELS" && rm -f "$MODELS/vosk-vn.zip"
fi

# Piper neural Vietnamese voice (offline TTS, used when there is no Azure key)
install -d "$MODELS/piper"
# These two models use a research-only training lineage. See the publisher's model card.
PV=https://huggingface.co/vnhellboy/vietnamese-piper-voices/resolve/main/vits-piper-vi_VN-altotram-medium/vi_VN-altotram-medium
dl "$PV.onnx" "$MODELS/piper/vi_VN-altotram-medium.onnx" || echo "!! Không tải được giọng nữ Piper"
dl "$PV.onnx.json" "$MODELS/piper/vi_VN-altotram-medium.onnx.json" || true
PVM=https://huggingface.co/vnhellboy/vietnamese-piper-voices/resolve/main/vits-piper-vi_VN-diemdam-medium/vi_VN-diemdam-medium
dl "$PVM.onnx" "$MODELS/piper/vi_VN-diemdam-medium.onnx" || echo "!! Không tải được giọng nam Piper"
dl "$PVM.onnx.json" "$MODELS/piper/vi_VN-diemdam-medium.onnx.json" || true
# English voice for "Học từ mới" and the English games
PE=https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium
dl "$PE.onnx" "$MODELS/piper/en_US-lessac-medium.onnx" || echo "!! Không tải được giọng tiếng Anh, sẽ dùng espeak"
dl "$PE.onnx.json" "$MODELS/piper/en_US-lessac-medium.onnx.json" || true

step "Nhạc, sách nói và video mẫu (giấy phép tự do, xem media/downloads.json)"
python3 "$APP/scripts/fetch_media.py" "$APP/media" || echo "!! Một số file mẫu chưa tải được, chạy lại install.sh sau"

step "MediaMTX $MEDIAMTX_VERSION"
if [ "$("$MTX/mediamtx" --version 2>/dev/null || true)" != "$MEDIAMTX_VERSION" ]; then
  tmp="$(mktemp -d)"
  for arch in linux_arm64 linux_arm64v8; do
    curl -fsSL -o "$tmp/m.tgz" \
      "https://github.com/bluenviron/mediamtx/releases/download/${MEDIAMTX_VERSION}/mediamtx_${MEDIAMTX_VERSION}_${arch}.tar.gz" && break
  done
  tar -xzf "$tmp/m.tgz" -C "$tmp" mediamtx
  install -d "$MTX"
  install -m 755 "$tmp/mediamtx" "$MTX/mediamtx"
  rm -rf "$tmp"
fi

step "Cấu hình $ETC (giữ nguyên file đã có)"
install -d "$ETC"
[ -f "$ETC/lamp-ai.toml" ] || install -m 644 "$SRC/config/lamp-ai.toml" "$ETC/lamp-ai.toml"
NEW_PASS=""
if [ ! -f "$ETC/secrets.env" ]; then
  NEW_PASS="${PARENT_PASSWORD:-$(python3 -c 'import secrets; print(secrets.token_urlsafe(9))')}"
  sed "s|^PARENT_PASSWORD=.*|PARENT_PASSWORD=$NEW_PASS|" "$SRC/config/secrets.env.example" > "$ETC/secrets.env"
fi
chown root:"$RUN_USER" "$ETC/secrets.env"
chmod 640 "$ETC/secrets.env"
PASS_NOW="$(grep -E '^PARENT_PASSWORD=' "$ETC/secrets.env" | cut -d= -f2-)"
sed -e "s|__PARENT_USER__|parent|" -e "s|__PARENT_PASS__|$PASS_NOW|" "$SRC/config/mediamtx.yml" > "$ETC/mediamtx.yml"
chown root:"$RUN_USER" "$ETC/mediamtx.yml"
chmod 640 "$ETC/mediamtx.yml"
install -d -o "$RUN_USER" -g "$RUN_USER" "$DATA"
usermod -aG audio,video,dialout "$RUN_USER"

step "Dịch vụ systemd (user: $RUN_USER)"
for svc in mediamtx lamp-brain lamp-camera; do
  sed "s|__USER__|$RUN_USER|" "$SRC/systemd/$svc.service" > "/etc/systemd/system/$svc.service"
done
systemctl daemon-reload
systemctl enable mediamtx lamp-brain lamp-camera
systemctl restart mediamtx
systemctl restart lamp-brain
sleep 2
systemctl restart lamp-camera

step "Màn hình 5\" (Electron)"
chown -R "$RUN_USER:$RUN_USER" "$APP/electron"
if [ "${SKIP_ELECTRON:-0}" != 1 ]; then
  sudo -u "$RUN_USER" bash -c "cd '$APP/electron' && npm install --no-audit --no-fund" \
    || echo "!! Cài Electron thất bại: màn hình sẽ dùng Chromium kiosk thay thế"
fi
install -d -o "$RUN_USER" -g "$RUN_USER" "$RUN_HOME/.config/autostart"
install -m 644 -o "$RUN_USER" -g "$RUN_USER" "$SRC/electron/lamp-ai-screen.desktop" "$RUN_HOME/.config/autostart/"

IP="$(hostname -I | awk '{print $1}')"
echo
echo "======================== XONG ========================"
echo "Màn hình 5\":          tự mở sau khi khởi động lại (hoặc chạy $APP/electron/start.sh)"
echo "Trang phụ huynh:      cấu hình LUMI_CLOUD_URL và LUMI_DEVICE_TOKEN (parent-web/README.md)"
echo "Màn hình Lumi:        http://$IP:8080/screen/"
[ -n "$NEW_PASS" ] && echo "Mật khẩu phụ huynh:   $NEW_PASS   <-- hãy lưu lại"
echo "Khóa API (Claude, Azure): sudo nano $ETC/secrets.env  rồi  sudo systemctl restart lamp-brain"
echo "Log:                  journalctl -u lamp-brain -u lamp-camera -f"
