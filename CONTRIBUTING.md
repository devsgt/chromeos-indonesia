# Kontribusi

Terima kasih sudah mau membantu komunitas ChromeOS Indonesia.

## Yang paling dibutuhkan

- **Pengalaman device nyata** — model Chromebook/laptop Flex kamu, versi
  ChromeOS, apa yang jalan dan apa yang tidak. Tambahkan ke
  [sensus device](docs/sensus-device.md).
- **Koreksi panduan** — langkah menu berubah antar versi ChromeOS; kalau
  panduan di sini tidak cocok dengan device kamu, itu bug, laporkan.
- **Topik FAQ baru** — pertanyaan yang berulang di grup layak jadi entri FAQ
  dan kata kunci bot admin.
- **Pola spam/jualan yang lolos** — untuk filter bot admin, sertakan contoh
  pesannya (tanpa data pribadi).

## Cara

1. Fork repo ini, buat branch, ubah, lalu buka Pull Request.
2. Bahasa campuran Indonesia-Inggris santai. Istilah Inggris jangan dipaksa
   diterjemahkan: screenshot tetap screenshot, upload tetap upload, factory
   reset tetap factory reset.
3. Klaim teknis sebut sumbernya atau device tempat kamu mengujinya.
4. Aturan moderasi bot baru wajib datang dengan tes kasus yang harus dihapus
   dan kasus yang harus lolos (`tools/bot-admin/test_bot.py`).

Tidak bisa coding? Tetap bisa kontribusi lewat issue: laporkan panduan yang
salah, usulkan topik, atau ceritakan device kamu.

## Tes sebelum PR

```bash
python3 tools/bot-admin/test_bot.py
```

CI menjalankan tes yang sama plus cek link markdown lokal di tiap push dan
Pull Request.
