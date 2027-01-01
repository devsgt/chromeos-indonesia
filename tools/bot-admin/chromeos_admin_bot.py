#!/usr/bin/env python3
"""Admin bot grup Telegram [UNOFFICIAL] Chrome OS — Indonesia.

Stdlib only, long polling, tanpa port masuk. Jalan di KizuSTB sebagai
service systemd user khusus. Token dari environment file mode 600,
tidak pernah dicetak ke log.

Fitur fase 1:
- welcome + aturan untuk member baru
- hapus link dari member yang bergabung < 24 jam (admin & owner bebas)
- anti flood: >6 pesan / 10 detik dari user yang sama
- perintah /rules /sensus /update /flex /linux /help, /id di private chat
- log tindakan moderasi ke owner (bila OWNER_ID diisi)
"""
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error
from collections import defaultdict, deque

TOKEN = os.environ.get("BOT_TOKEN", "")
OWNER_ID = int(os.environ.get("OWNER_ID", "0") or 0)
ALLOWED_USERNAME = os.environ.get("ALLOWED_CHAT_USERNAME", "ChromeOS_Indonesia").lstrip("@").lower()
ALLOWED_CHAT_ID = int(os.environ.get("ALLOWED_CHAT_ID", "0") or 0)
STATE_PATH = os.environ.get("STATE_PATH", "/var/lib/chromeos-admin-bot/state.json")
NEW_MEMBER_LINK_HOURS = 24
FLOOD_MAX = 6
FLOOD_WINDOW = 10
WARN_DELETE_AFTER = 30

LINK_RE = re.compile(r"(https?://|www\.|t\.me/|telegram\.me/|\b[a-z0-9-]+\.(com|net|org|io|id|xyz|top|click|link)\b)", re.I)

RULES = (
    "Aturan grup [UNOFFICIAL] Chrome OS — Indonesia:\n"
    "1. Bahasa Indonesia santai; istilah teknis Inggris tidak masalah.\n"
    "2. Tanya: sebut device, versi ChromeOS, dan sudah coba apa.\n"
    "3. Dilarang: spam, jualan/affiliate tanpa izin, link mencurigakan, SARA, doxing.\n"
    "4. Member baru <24 jam belum boleh kirim link (anti spam).\n"
    "5. Admin boleh hapus pesan & keluarkan pelanggar berulang."
)
SENSUS = (
    "Sensus device, balas dengan format:\n"
    "Device: (mis. Lenovo 100e / laptop Flex HP EliteBook 840)\n"
    "ChromeOS versi: (Settings > About ChromeOS)\n"
    "Dipakai buat: (kerja / sekolah / oprek)"
)
UPDATE = (
    "Cek update: Settings > About ChromeOS > Check for updates, lalu restart.\n"
    "Stable terakhir yang kami catat: ChromeOS 158 (build 16868.42.0, patch keamanan Desember 2026). "
    "Rollout bertahap, jadi kalau belum muncul tunggu beberapa hari. Jangan pindah channel Beta/Dev "
    "hanya buat kejar versi — balik ke Stable wajib Powerwash (semua data lokal hilang)."
)
FLEX = (
    "ChromeOS Flex = ChromeOS untuk laptop/PC lama (Windows/Mac). Gratis, ringan, update otomatis.\n"
    "Sebelum install: cek daftar model tersertifikasi Google, backup data (install menghapus isi disk), "
    "dan sadari batasnya — tidak ada Google Play/Android apps seperti Chromebook asli, "
    "dan hardware sangat lama bisa mentok di versi tertentu."
)
LINUX = (
    "Linux di Chromebook (Crostini): Settings > Advanced > Developers > Linux development environment > Turn on.\n"
    "Dapat terminal Debian buat VS Code, git, Python, dll. File Linux terpisah dari file ChromeOS, "
    "akses folder lewat Files > Linux files. Matikan lagi dari menu yang sama bila tidak dipakai."
)
FAQ = [
    (r"play ?store|android apps?|aplikasi android",
     "Google Play/Android apps hanya di Chromebook asli yang mendukung, bukan ChromeOS Flex. "
     "Cek Settings > Apps > Google Play Store. Kalau tidak ada menunya, device memang tidak mendukung — "
     "pakai versi web-nya di Chrome."),
    (r"powerwash|reset pabrik|factory reset",
     "Powerwash = reset pabrik, semua data lokal & akun terhapus. Backup dulu file di Downloads. "
     "Settings > Advanced > Reset > Powerwash. Buat jual/beli bekas ini wajib."),
    (r"developer mode|mode developer|dev mode",
     "Developer mode membuka akses sistem tapi mematikan verified boot — keamanan turun dan update bisa bermasalah. "
     "Untuk kebanyakan kebutuhan cukup Linux (Crostini), ketik /linux. Jangan aktifkan hanya ikut tutorial lama."),
    (r"\baue\b|update (sudah )?habis|tidak dapat update|end of life|eol",
     "AUE = tanggal akhir update otomatis device. Cek Settings > About ChromeOS > Additional details. "
     "Lewat AUE device masih bisa dipakai, tapi tidak dapat patch keamanan — pertimbangkan ganti atau batasi pemakaian sensitif."),
    (r"screenshot|tangkapan layar",
     "Screenshot Chromebook: Ctrl + tombol Show windows (kotak dengan dua garis), atau Shift+Ctrl+Show windows untuk pilih area. "
     "Hasilnya di folder Downloads / panel Tote kanan bawah."),
    (r"caps ?lock|tombol search|launcher key",
     "Chromebook tidak punya Caps Lock; tombol Search/Launcher menggantikannya. "
     "Alt+Search = Caps Lock. Remap di Settings > Device > Keyboard."),
    (r"printer|cetak|ngeprint",
     "Printer di ChromeOS: Settings > Advanced > Printing > Printers > Add. "
     "Printer jaringan/USB modern umumnya langsung dikenali; driver khusus Windows tidak bisa dipasang."),
    (r"microsoft office|ms office|\bword\b|\bexcel\b|\bpowerpoint\b",
     "Office di Chromebook pakai versi web (office.com / Microsoft 365) atau Google Docs/Sheets/Slides yang bisa mode offline. "
     "Aplikasi Office Android terbatas dan tidak semua Chromebook mendukung."),
    (r"whatsapp|\bwa\b di chromebook",
     "WhatsApp di Chromebook paling stabil lewat WhatsApp Web di Chrome. Aplikasi Android WhatsApp sering bermasalah "
     "soal verifikasi di Chromebook, jadi jangan andalkan itu."),
    (r"recovery|usb recovery|chromeos is missing|os verification",
     "Pesan recovery/OS missing: buat USB recovery pakai Chromebook Recovery Utility di Chrome (device lain), "
     "lalu ikuti petunjuk di layar. Data lokal akan terhapus — ini jalan terakhir sesudah Powerwash gagal."),
    (r"baterai boros|baterai cepat habis|battery drain",
     "Baterai boros: cek Settings > Device > Power, tutup tab/aplikasi berat, turunkan brightness, "
     "dan cek update di /update. Sebut device + umur baterai kalau mau dibantu lebih dalam."),
    (r"wifi|wi-fi|bluetooth",
     "WiFi/Bluetooth bermasalah: restart dulu, lupakan jaringan lalu sambung ulang, dan cek update (/update). "
     "Di ChromeOS Flex, WiFi/Bluetooth adalah komponen yang paling sering tidak kompatibel — sebut model laptopnya."),
]
FAQ_QUESTION_RE = re.compile(
    r"\?|\bcara\b|\bgimana\b|\bbagaimana\b|\bkenapa\b|\bbisa\b|\bapa\b|tidak bisa|nggak bisa|gagal|error|masalah", re.I)

# Anti jualan: sinyal penjual. Satu sinyal lemah tidak cukup (diskusi harga
# dan niat beli tetap boleh); frasa kuat atau >=2 sinyal = hapus.
SALES_STRONG = [r"\bdijual\b", r"ready stock", r"minat (dm|wa|chat)", r"harga\s*(rp|idr|\d)",
                r"\brekber\b", r"checkout (di|lewat|via)", r"link (shopee|tokopedia|tiktok shop)"]
SALES_WEAK = [r"\bjual\b", r"\bpromo\b", r"\bdiskon\b", r"\bcod\b", r"\bnego\b", r"\bgaransi toko\b",
              r"dm saya", r"wa saya", r"hubungi saya", r"\bpo\b.{0,20}(hari|minggu)", r"stok (terbatas|ready)"]
SALES_STRONG_RE = [re.compile(p, re.I) for p in SALES_STRONG]
SALES_WEAK_RE = [re.compile(p, re.I) for p in SALES_WEAK]


def sales_score(text):
    strong = sum(1 for r in SALES_STRONG_RE if r.search(text))
    weak = sum(1 for r in SALES_WEAK_RE if r.search(text))
    return strong, weak


def is_sales_post(text):
    strong, weak = sales_score(text)
    return strong >= 1 or weak >= 2


def faq_answer(text):
    if not FAQ_QUESTION_RE.search(text):
        return None
    for pattern, answer in FAQ:
        if re.search(pattern, text, re.I):
            return answer
    return None


COMMANDS = {"/rules": RULES, "/aturan": RULES, "/sensus": SENSUS, "/update": UPDATE,
            "/flex": FLEX, "/linux": LINUX,
            "/faq": "Tanya saja pakai kata kunci, bot jawab otomatis: play store, powerwash, "
                    "developer mode, AUE, screenshot, caps lock, printer, office, whatsapp, "
                    "recovery, baterai, wifi/bluetooth. Perintah lain: /rules /sensus /update /flex /linux",
            "/help": "Perintah: /rules /sensus /update /flex /linux /faq"}


def contains_link(msg):
    text = msg.get("text") or msg.get("caption") or ""
    if LINK_RE.search(text):
        return True
    for ent in (msg.get("entities") or []) + (msg.get("caption_entities") or []):
        if ent.get("type") in ("url", "text_link"):
            return True
    return False


def is_new_member(joined_at, now, hours=NEW_MEMBER_LINK_HOURS):
    return joined_at is not None and (now - joined_at) < hours * 3600


class Bot:
    def __init__(self, token=TOKEN):
        self.base = f"https://api.telegram.org/bot{token}"
        self.state = self._load_state()
        self.flood = defaultdict(deque)
        self.warned_at = {}
        self.faq_at = {}  # (user_id, jawaban) -> waktu terakhir, cooldown 10 menit
        self.admin_cache = {}  # (chat_id, user_id) -> (is_admin, expiry)
        self.pending_deletes = []  # (when, chat_id, message_id)

    def _load_state(self):
        try:
            with open(STATE_PATH) as f:
                s = json.load(f)
            s.setdefault("offset", 0)
            s.setdefault("joined", {})
            return s
        except Exception:
            return {"offset": 0, "joined": {}}

    def save_state(self):
        os.makedirs(os.path.dirname(STATE_PATH) or ".", exist_ok=True)
        tmp = STATE_PATH + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.state, f)
        os.replace(tmp, STATE_PATH)

    def api(self, method, payload=None, timeout=35):
        data = json.dumps(payload or {}).encode()
        req = urllib.request.Request(
            f"{self.base}/{method}", data=data,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:300]
            print(f"API {method} HTTP {e.code}: {body}", flush=True)
            return None
        except Exception as e:
            print(f"API {method} error: {type(e).__name__}", flush=True)
            return None
        if not out.get("ok"):
            print(f"API {method} not ok: {str(out)[:300]}", flush=True)
            return None
        return out.get("result")

    def send(self, chat_id, text, reply_to=None):
        p = {"chat_id": chat_id, "text": text, "disable_web_page_preview": True}
        if reply_to:
            p["reply_to_message_id"] = reply_to
        return self.api("sendMessage", p)

    def delete(self, chat_id, message_id):
        return self.api("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

    def warn(self, chat_id, text):
        m = self.send(chat_id, text)
        if m:
            self.pending_deletes.append((time.time() + WARN_DELETE_AFTER, chat_id, m["message_id"]))

    def log_owner(self, text):
        print(text, flush=True)
        if OWNER_ID:
            self.send(OWNER_ID, "[ChromeOS ID bot] " + text)

    def chat_allowed(self, chat):
        if ALLOWED_CHAT_ID and chat.get("id") == ALLOWED_CHAT_ID:
            return True
        return (chat.get("username") or "").lower() == ALLOWED_USERNAME

    def is_admin(self, chat_id, user_id):
        if user_id == OWNER_ID:
            return True
        key = (chat_id, user_id)
        cached = self.admin_cache.get(key)
        if cached and cached[1] > time.time():
            return cached[0]
        member = self.api("getChatMember", {"chat_id": chat_id, "user_id": user_id})
        admin = bool(member and member.get("status") in ("creator", "administrator"))
        self.admin_cache[key] = (admin, time.time() + 600)
        return admin

    def handle(self, msg, now=None):
        now = now or time.time()
        chat = msg.get("chat") or {}
        user = msg.get("from") or {}
        chat_id, user_id = chat.get("id"), user.get("id")
        if not chat_id or user.get("is_bot"):
            return
        text = (msg.get("text") or "").strip()

        # Private chat: hanya /start /id /help
        if chat.get("type") == "private":
            if text.startswith("/id"):
                self.send(chat_id, f"ID Telegram kamu: {user_id}")
            elif text.startswith(("/start", "/help")):
                self.send(chat_id, "Bot admin grup [UNOFFICIAL] Chrome OS — Indonesia. "
                                   "Tambahkan saya ke grup dan jadikan admin (izin hapus pesan). "
                                   "Ketik /id untuk melihat ID Telegram kamu.")
            return

        if not self.chat_allowed(chat):
            return  # grup lain: diam, jangan ikut campur

        # Member baru
        for new in msg.get("new_chat_members") or []:
            if new.get("is_bot"):
                continue
            self.state["joined"][str(new["id"])] = now
            self.save_state()
            name = new.get("first_name") or "teman"
            self.send(chat_id, f"Selamat datang, {name}! 👋\n\n{RULES}\n\n{SENSUS}")

        if msg.get("left_chat_member"):
            return

        # Anti flood (admin bebas)
        dq = self.flood[user_id]
        dq.append(now)
        while dq and now - dq[0] > FLOOD_WINDOW:
            dq.popleft()
        if len(dq) > FLOOD_MAX and not self.is_admin(chat_id, user_id):
            self.delete(chat_id, msg["message_id"])
            if now - self.warned_at.get(user_id, 0) > 60:
                self.warned_at[user_id] = now
                self.warn(chat_id, f"{user.get('first_name','')} pelan-pelan ya, jangan flood 🙏")
                self.log_owner(f"Flood dihapus: user {user_id} di chat {chat_id}")
            return

        # Link dari member baru <24 jam
        joined_at = self.state["joined"].get(str(user_id))
        if contains_link(msg) and is_new_member(joined_at, now) \
                and not self.is_admin(chat_id, user_id):
            self.delete(chat_id, msg["message_id"])
            self.warn(chat_id, f"{user.get('first_name','')} link dari member baru (<24 jam) "
                               "dihapus otomatis buat anti spam. Kenalan dulu lewat /sensus ya 🙏")
            self.log_owner(f"Link member baru dihapus: user {user_id} di chat {chat_id}")
            return

        # Anti jualan (admin & owner bebas; diskusi harga/niat beli lolos)
        if text and is_sales_post(text) and not self.is_admin(chat_id, user_id):
            self.delete(chat_id, msg["message_id"])
            self.warn(chat_id, f"{user.get('first_name','')} jualan tanpa izin admin dihapus ya 🙏 "
                               "Minta izin admin dulu kalau mau posting jual-beli.")
            self.log_owner(f"Postingan jualan dihapus: user {user_id} di chat {chat_id}: {text[:120]}")
            return

        # Perintah
        cmd = text.split()[0].split("@")[0].lower() if text.startswith("/") else ""
        if cmd in COMMANDS:
            self.send(chat_id, COMMANDS[cmd], reply_to=msg["message_id"])
            return

        # FAQ keyword (hanya pertanyaan, cooldown 10 menit per user+topik)
        answer = faq_answer(text) if text else None
        if answer:
            key = (user_id, answer[:40])
            if now - self.faq_at.get(key, 0) > 600:
                self.faq_at[key] = now
                self.send(chat_id, answer, reply_to=msg["message_id"])

    def run(self):
        me = self.api("getMe")
        if not me:
            print("getMe gagal — token salah atau jaringan bermasalah. Keluar.", flush=True)
            return 1
        print(f"Bot hidup: @{me.get('username')} grup=@{ALLOWED_USERNAME}", flush=True)
        while True:
            updates = self.api("getUpdates", {
                "offset": self.state["offset"], "timeout": 30,
                "allowed_updates": ["message"]}) or []
            for u in updates:
                self.state["offset"] = u["update_id"] + 1
                if u.get("message"):
                    try:
                        self.handle(u["message"])
                    except Exception as e:
                        print(f"handle error: {type(e).__name__}: {e}", flush=True)
            if updates:
                self.save_state()
            now = time.time()
            due = [p for p in self.pending_deletes if p[0] <= now]
            self.pending_deletes = [p for p in self.pending_deletes if p[0] > now]
            for _, cid, mid in due:
                self.delete(cid, mid)


if __name__ == "__main__":
    if not TOKEN:
        print("BOT_TOKEN kosong.", file=sys.stderr)
        sys.exit(2)
    sys.exit(Bot().run())
