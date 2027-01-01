# FAQ ChromeOS Indonesia

Pertanyaan yang paling sering muncul di grup. Di grup Telegram, bot admin
menjawab topik-topik ini otomatis bila ditanyakan dengan kata kuncinya.

## Bisa install Play Store / aplikasi Android?

Hanya di Chromebook asli yang mendukung, bukan ChromeOS Flex. Cek
Settings > Apps > Google Play Store. Kalau menunya tidak ada, device memang
tidak mendukung — pakai versi web-nya di Chrome.

## Powerwash itu apa?

Reset pabrik, semua data lokal dan akun terhapus. Backup Downloads dulu,
lalu Settings > Advanced > Reset > Powerwash.

## Perlu developer mode?

Hampir tidak pernah. Developer mode mematikan verified boot. Untuk coding
cukup Linux (Crostini), lihat [panduan Linux](linux-crostini.md).

## Update saya sudah habis (AUE)?

Cek Settings > About ChromeOS > Additional details. Lewat AUE device masih
bisa dipakai tapi tanpa patch keamanan. Lihat
[Mulai dari Sini](mulai-dari-sini.md#aue-tanggal-akhir-update).

## Screenshot bagaimana?

`Ctrl` + Show windows, atau `Shift+Ctrl+Show windows` untuk pilih area.

## Caps Lock di mana?

Chromebook tidak punya tombol Caps Lock. `Alt` + Search/Launcher adalah
Caps Lock. Remap di Settings > Device > Keyboard.

## Printer bisa?

Settings > Advanced > Printing > Printers > Add. Printer jaringan/USB
modern umumnya langsung dikenali; driver khusus Windows tidak bisa dipasang.

## Microsoft Office / Word / Excel?

Pakai versi web (office.com / Microsoft 365) atau Google Docs/Sheets/Slides
yang mendukung mode offline.

## WhatsApp di Chromebook?

Paling stabil lewat WhatsApp Web di Chrome. Aplikasi Android WhatsApp sering
bermasalah soal verifikasi di Chromebook.

## Muncul pesan recovery / ChromeOS is missing?

Buat USB recovery dengan Chromebook Recovery Utility di Chrome dari device
lain, lalu ikuti petunjuk di layar. Data lokal akan terhapus; ini jalan
terakhir sesudah Powerwash gagal.

## Baterai boros?

Cek Settings > Device > Power, tutup tab/aplikasi berat, turunkan
brightness, dan pastikan update terbaru. Bertanya di grup? Sebut device dan
umur baterainya.

## WiFi / Bluetooth bermasalah?

Restart, lupakan jaringan lalu sambung ulang, cek update. Di ChromeOS Flex,
WiFi/Bluetooth adalah komponen yang paling sering tidak kompatibel — sebut
model laptopnya saat bertanya.
