#!/bin/bash
# Setup bot admin ChromeOS Indonesia di KizuSTB. Jalankan sebagai root.
# Token dibaca dengan echo mati, tidak pernah dicetak, disimpan mode 600.
set -euo pipefail

BOT_SRC="/opt/chromeos-admin-bot/chromeos_admin_bot.py"
ENV_FILE="/etc/chromeos-admin-bot.env"
UNIT="/etc/systemd/system/chromeos-admin-bot.service"

[ "$(id -u)" = "0" ] || { echo "Jalankan dengan sudo."; exit 1; }
[ -f "$BOT_SRC" ] || { echo "File bot tidak ada di $BOT_SRC"; exit 1; }

id chromeosbot >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin chromeosbot
mkdir -p /var/lib/chromeos-admin-bot
chown chromeosbot:chromeosbot /var/lib/chromeos-admin-bot
chmod 700 /var/lib/chromeos-admin-bot

printf "Token bot dari BotFather (tidak tampil saat diketik): "
read -r -s TOKEN; echo
TOKEN="$(printf '%s' "$TOKEN" | tr -d '[:space:]')"
if ! printf '%s' "$TOKEN" | grep -Eq '^[0-9]{6,}:[A-Za-z0-9_-]{30,}$'; then
  echo "Format token tidak masuk akal, berhenti. Tidak ada yang diubah."; exit 1
fi
printf "ID Telegram Yoga (angka, dari @userinfobot): "
read -r OWNER_ID
OWNER_ID="$(printf '%s' "$OWNER_ID" | tr -d '[:space:]')"
if ! printf '%s' "$OWNER_ID" | grep -Eq '^[0-9]{5,}$'; then
  echo "ID harus angka, berhenti."; exit 1
fi

echo "Validasi token ke Telegram (getMe)..."
BOT_USERNAME="$(BOT_TOKEN="$TOKEN" python3 - <<'PY'
import json, os, urllib.request
tok = os.environ["BOT_TOKEN"]
with urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/getMe", timeout=20) as r:
    out = json.load(r)
assert out.get("ok"), out
print(out["result"]["username"])
PY
)"
echo "Token valid, bot: @$BOT_USERNAME"

umask 077
cat > "$ENV_FILE" <<EOF
BOT_TOKEN=$TOKEN
OWNER_ID=$OWNER_ID
ALLOWED_CHAT_USERNAME=ChromeOS_Indonesia
STATE_PATH=/var/lib/chromeos-admin-bot/state.json
EOF
chown root:chromeosbot "$ENV_FILE"
chmod 640 "$ENV_FILE"
unset TOKEN

cat > "$UNIT" <<'EOF'
[Unit]
Description=Bot admin grup Telegram ChromeOS Indonesia
After=network-online.target
Wants=network-online.target

[Service]
User=chromeosbot
EnvironmentFile=/etc/chromeos-admin-bot.env
ExecStart=/usr/bin/python3 /opt/chromeos-admin-bot/chromeos_admin_bot.py
Restart=always
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/var/lib/chromeos-admin-bot
MemoryMax=128M

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now chromeos-admin-bot.service
sleep 3
systemctl is-active chromeos-admin-bot.service
journalctl -u chromeos-admin-bot.service -n 5 --no-pager
echo "Selesai. Langkah terakhir di Telegram: tambahkan @$BOT_USERNAME ke grup, jadikan admin (izin Delete messages), lalu tes /rules di grup."
