# Custom ChromiumOS: Jalur Eksperimen Komunitas

Selain panduan Chromebook dan ChromeOS Flex resmi, komunitas ini juga
mengeksplorasi **custom ChromiumOS** — image hasil rakitan komunitas untuk
hardware yang tidak didukung resmi. Dokumen ini peta jalurnya, supaya
eksperimennya rapi dan tidak mencampuradukkan yang resmi dengan yang oprek.

> ⚠️ **Peringatan:** jalur custom bisa menghapus seluruh isi disk, mematikan
> verified boot, dan tidak menjamin update, Google Play, Widevine, atau
> fitur proprietary lain. Jangan di device utama berisi data penting.
> Backup dulu, selalu.

## Tiga level

| Level | Jalur | Untuk siapa | Risiko |
|---|---|---|---|
| 1 | **ChromeOS Flex resmi** | Semua orang, laptop lama | Rendah, didukung Google |
| 2 | **Brunch Framework** | Pengoprek x86_64 yang mau rasa ChromeOS asli + Play Store | Sedang–tinggi, tidak resmi |
| 3 | **Build ChromiumOS sendiri** | Developer, overlay & board sendiri | Tinggi, butuh mesin build besar |

### Level 1 — Flex resmi

Mulai dari [panduan ChromeOS Flex](chromeos-flex.md). Ini rekomendasi
default komunitas untuk laptop lama.

### Level 2 — Brunch Framework

Brunch membuat image ChromeOS generik x86_64 dari recovery image resmi,
dengan kernel custom dan patch userspace, supaya ChromeOS jalan di PC yang
tidak didukung resmi — termasuk peluang Google Play yang tidak ada di Flex.

Catatan jujur:

- Ini **bukan cara resmi** ChromeOS bekerja; update bisa mematahkan
  kompatibilitas dan data bisa hilang. Framework-nya sendiri memperingatkan
  hal ini.
- Install menghapus isi disk tujuan.
- Hardware yang didukung mengikuti kompatibilitas kernel Linux; kamera,
  mikrofon, dan touchpad kadang perlu troubleshooting.
- Recovery image harus cocok dengan generasi CPU (mis. Intel 8th/9th Gen,
  10th Gen, 11th Gen, AMD Ryzen punya board berbeda).

Repo ini tidak mendistribusikan image ChromeOS. Yang kami kumpulkan adalah
panduan Bahasa Indonesia dan laporan device member yang terbukti jalan.

### Level 3 — Build ChromiumOS sendiri

ChromiumOS adalah proyek open source di balik ChromeOS. Membangun image
sendiri berarti bekerja dengan source tree ChromiumOS, memilih atau membuat
**board** dan **overlay** (konfigurasi hardware + paket), lalu
`build_image` menghasilkan image bootable.

Realitanya:

- Butuh mesin build Linux x86_64 yang besar dan waktu build panjang.
- Hasil build ChromiumOS **bukan** ChromeOS: komponen proprietary Google
  (Play Store, Widevine L1, dll.) tidak ikut.
- Cocok untuk belajar sistem operasi dan eksperimen hardware, bukan jalan
  pintas mendapat ChromeOS gratis.

Target komunitas di level ini: satu overlay eksperimen terdokumentasi untuk
hardware yang umum di Indonesia, dibangun dan diuji terbuka. Belum ada image
rilis — ini roadmap, bukan janji.

## Aturan main eksperimen

1. Sebut levelnya (Flex / Brunch / build sendiri) di setiap laporan.
2. Laporan device wajib: model, CPU, RAM, storage, WiFi, yang jalan dan
   yang tidak jalan.
3. Jangan upload image recovery ChromeOS atau komponen proprietary ke repo.
4. Panduan custom wajib membawa peringatan penghapusan data di bagian atas.
