# Bot Admin Grup Telegram

Bot penjaga pintu grup [ChromeOS Indonesia](https://t.me/ChromeOS_Indonesia):
welcome, anti spam link member baru, anti flood, anti jualan, dan FAQ
keyword 12 topik. Python stdlib saja, long polling, ±11 MB RAM, jalan di STB.

```bash
BOT_TOKEN=... OWNER_ID=... ALLOWED_CHAT_USERNAME=ChromeOS_Indonesia \
  python3 chromeos_admin_bot.py
```

Di @BotFather, `/setprivacy` harus **Disable**, lalu jadikan bot admin grup
dengan izin Delete messages. Token jangan pernah di-commit.

Deploy systemd: `chromeos-bot-setup.sh` (user khusus, env mode terbatas,
restart otomatis, MemoryMax 128M). Tes: `python3 test_bot.py` (27 tes mock).
