#!/usr/bin/env python3
import os, sys, tempfile
os.environ["STATE_PATH"] = tempfile.mktemp(suffix=".json")
os.environ["OWNER_ID"] = "111"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chromeos_admin_bot as b

fails = []
def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    if not cond: fails.append(name)

check("link http", b.contains_link({"text": "cek https://example.com"}))
check("link t.me", b.contains_link({"text": "join t.me/grupspam"}))
check("link entity", b.contains_link({"text": "klik", "entities": [{"type": "text_link"}]}))
check("bukan link", not b.contains_link({"text": "device saya Lenovo 100e versi 158"}))
check("member baru", b.is_new_member(1000, 1000 + 3600))
check("member lama", not b.is_new_member(1000, 1000 + 25 * 3600))
check("member tak dikenal bukan baru", not b.is_new_member(None, 999999))

bot = b.Bot(token="x")
calls = []
bot.api = lambda m, p=None, timeout=35: calls.append((m, p)) or {"message_id": 99, "status": "member"}
GROUP = {"id": -1001, "type": "supergroup", "username": "ChromeOS_Indonesia"}
now = 1_800_000_000

# welcome member baru
bot.handle({"message_id": 1, "chat": GROUP, "from": {"id": 222, "first_name": "A"},
            "new_chat_members": [{"id": 222, "first_name": "A"}]}, now=now)
check("welcome terkirim", any(m == "sendMessage" and "Selamat datang" in p["text"] for m, p in calls))
check("joined tercatat", bot.state["joined"].get("222") == now)

# link member baru dihapus
calls.clear()
bot.handle({"message_id": 2, "chat": GROUP, "from": {"id": 222, "first_name": "A"},
            "text": "promo https://spam.example.com"}, now=now + 60)
check("link member baru dihapus", any(m == "deleteMessage" and p["message_id"] == 2 for m, p in calls))

# link member lama lolos
calls.clear()
bot.handle({"message_id": 3, "chat": GROUP, "from": {"id": 333, "first_name": "B"},
            "text": "sumber https://support.google.com"}, now=now)
check("link member lama lolos", not any(m == "deleteMessage" for m, p in calls))

# owner bebas link walau baru
bot.state["joined"]["111"] = now
calls.clear()
bot.handle({"message_id": 4, "chat": GROUP, "from": {"id": 111, "first_name": "Yoga"},
            "text": "https://t.me/ChromeOS_Indonesia"}, now=now + 60)
check("owner bebas link", not any(m == "deleteMessage" for m, p in calls))

# perintah /sensus
calls.clear()
bot.handle({"message_id": 5, "chat": GROUP, "from": {"id": 333, "first_name": "B"},
            "text": "/sensus"}, now=now)
check("/sensus balas", any(m == "sendMessage" and "Device:" in p["text"] for m, p in calls))

# grup lain diabaikan
calls.clear()
bot.handle({"message_id": 6, "chat": {"id": -9, "type": "supergroup", "username": "grup_lain"},
            "from": {"id": 333}, "text": "/rules"}, now=now)
check("grup lain diam", calls == [])

# flood: 7 pesan cepat, yang ke-7 dihapus
calls.clear(); bot.flood.clear()
for i in range(7):
    bot.handle({"message_id": 10 + i, "chat": GROUP, "from": {"id": 444, "first_name": "C"},
                "text": f"halo {i}"}, now=now + i)
check("flood dihapus", any(m == "deleteMessage" and p["message_id"] == 16 for m, p in calls))

# private /id
calls.clear()
bot.handle({"message_id": 20, "chat": {"id": 555, "type": "private"},
            "from": {"id": 555}, "text": "/id"}, now=now)
check("/id private", any("555" in p["text"] for m, p in calls if m == "sendMessage"))

# FAQ keyword
check("faq play store", "Flex" in (b.faq_answer("cara install play store gimana?") or ""))
check("faq powerwash", "Powerwash" in (b.faq_answer("powerwash itu apa?") or ""))
check("faq bukan pertanyaan diam", b.faq_answer("play store saya aman aman saja") is None)
check("faq topik asing diam", b.faq_answer("cara masak nasi gimana?") is None)

calls.clear(); bot.flood.clear()
bot.handle({"message_id": 30, "chat": GROUP, "from": {"id": 666, "first_name": "D"},
            "text": "gimana cara screenshot di chromebook?"}, now=now)
check("faq terkirim di grup", any(m == "sendMessage" and "Ctrl" in p["text"] for m, p in calls))
calls.clear()
bot.handle({"message_id": 31, "chat": GROUP, "from": {"id": 666, "first_name": "D"},
            "text": "gimana cara screenshot di chromebook?"}, now=now + 60)
check("faq cooldown", not any(m == "sendMessage" for m, p in calls))

# anti jualan
check("jualan kuat", b.is_sales_post("Dijual Chromebook Lenovo, harga Rp1,5jt minat DM"))
check("jualan dua sinyal lemah", b.is_sales_post("promo diskon minggu ini, dm saya"))
check("diskusi harga lolos", not b.is_sales_post("harga Chromebook bekas sekarang berapa ya?"))
check("niat beli lolos", not b.is_sales_post("mau beli chromebook bekas, rekomendasi apa?"))
check("satu sinyal lemah lolos", not b.is_sales_post("dulu saya jual laptop lama saya"))

calls.clear(); bot.flood.clear()
bot.handle({"message_id": 40, "chat": GROUP, "from": {"id": 777, "first_name": "E"},
            "text": "Dijual HP Chromebook, ready stock, minat DM"}, now=now)
check("jualan dihapus di grup", any(m == "deleteMessage" and p["message_id"] == 40 for m, p in calls))
calls.clear(); bot.flood.clear()
bot.handle({"message_id": 41, "chat": GROUP, "from": {"id": 111, "first_name": "Yoga"},
            "text": "Dijual Chromebook punya saya, harga Rp1jt"}, now=now)
check("owner boleh jualan", not any(m == "deleteMessage" for m, p in calls))

print("GAGAL:", fails if fails else "tidak ada")
sys.exit(1 if fails else 0)
