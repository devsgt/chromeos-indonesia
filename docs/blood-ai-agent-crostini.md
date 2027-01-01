# Blood + AI Agent di Crostini

Blood adalah programming language yang didesain buat ditulis AI agent:
`blood check` cepat, error message-nya menunjuk perbaikan persisnya, dan
hasil build-nya binary kecil yang cuma butuh libc. Panduan ini resep
menjalankannya di Linux container ChromeOS (Crostini), plus pola agent loop-nya.

> ⚠️ **Status bukti, jujur:** teruji di emulasi Crostini (rootfs resmi
> Debian 12 bookworm + Debian 13 trixie di VM, userland dan glibc persis
> isi Crostini), **belum di perangkat ChromeOS asli**. Yang belum terbukti:
> forwarding localhost Crostini ke browser ChromeOS, hardware lama tanpa
> AVX2, dan arm64. Angka di bawah hasil ukur kami sendiri, 2 Jan 2027,
> Blood 0.0.30 (pre-alpha).

## Kenapa Crostini

Agent tidak hidup di shell ChromeOS, ChromeOS terkunci dan memang tidak ada
jalur resminya. Agent hidup di Crostini: container Debian dengan apt penuh,
terminal, dan filesystem sendiri. Polanya sama seperti agent lokal lain di
Linux, cuma host-nya Chromebook/Flex.

## Resep install

Aktifkan Linux dulu, lihat [Linux (Crostini)](linux-crostini.md). Di dalam
terminal Crostini:

```bash
# Debian 12 bookworm (Crostini perangkat lama): default clang 14, kurang baru
sudo apt install clang-16 lld-16

# Debian 13 trixie (ChromeOS baru): default sudah cukup
sudo apt install clang lld
```

Blood butuh Clang 16+ buat build native, dan lld yang seversi buat wasm.
Sesudah itu install Blood dari release resminya
([github.com/anomalyco/blood](https://github.com/anomalyco/blood)) ke
`~/.blood`, tanpa sudo. Di emulasi kami install segar makan 24,2 detik,
toolchain total 246 MB. Bukan kecil, yang kecil hasil compile-nya.

## Agent loop yang terbukti

```text
agent nulis .blood -> blood check (cepat) -> baca diagnostic -> perbaiki
                   -> blood build (di akhir saja) -> binary jalan / UI localhost
```

Angka ukur di emulasi bookworm:

- `blood check` sesudah edit satu baris: median **0,189 detik**
- Diagnostic-nya actionable, contoh nyata dari demo kami:
  `expected i64, found i32: convert it with .to_i64()` lengkap baris:kolom.
  Satu perbaikan, check berikutnya lulus.
- `blood build` native: 5,7–13,7 detik tergantung program. Ini titik
  lambatnya, makanya loop yang benar pakai check/test, build di akhir.
- Binary hasil: 154–215 KB, dynamic cuma libc. Binary yang sama jalan di
  container bersih bookworm maupun trixie **tanpa toolchain terpasang**,
  jadi hasil build bisa dibagikan ke Crostini lain tanpa install Blood.
- Tool CSV 200.000 baris: runtime median 0,057 detik, output identik
  dengan padanan Python-nya.
- Wasm: build 0,47 detik, jalan di Node WASI. Catatan pre-alpha: wasm
  belum bisa `std.sys.Fs`, baru Stdio.

UI buat user: server kecil di container listen localhost, dibuka dari
browser ChromeOS. Di emulasi sisi container-nya terbukti (curl dari host
berhasil); forwarding localhost Crostini ke browser itu perilaku
terdokumentasi ChromeOS, tapi di sini belum kami buktikan di perangkat.

## Risiko hardware lama: AVX2

Toolchain Blood x86_64 dan binary hasil default sama-sama mengandung
instruksi AVX2 (x86-64-v3). Chromebook/Flex lama tanpa AVX2 berisiko tidak
bisa menjalankan compiler-nya sama sekali. Ini belum terbukti maupun
tersangkal, host uji kami punya AVX2.

Mitigasi output-nya terbukti: build dengan `BLOOD_CPU=generic` menghasilkan
binary tanpa instruksi AVX2, output tetap benar. Jadi agent di mesin baru
bisa build binary aman buat mesin lama; compiler-nya sendiri tetap butuh
mesin yang cukup baru.

## Batas pre-alpha

- Versi 0.0.30, sintaks masih berubah antar versi (ada `blood rewrite`
  buat migrasi).
- Build native belasan detik buat program kecil.
- Toolchain 246 MB, pikirkan storage Chromebook yang sempit.

Vonis kami: enak buat tool kecil yang ditulis agent di lab (parser,
checker, agregator), jangan jadikan fondasi produksi dulu. Pantau sambil
pakai terbatas.

## Bantu buktikan di perangkat asli

Punya Chromebook/Flex/Brunch dengan Crostini? Ulangi resep di atas dan
laporkan lewat [issue laporan device](https://github.com/devsgt/chromeos-indonesia/issues/new?template=laporan-device.md):
model, CPU (ada AVX2 atau tidak), versi ChromeOS, versi Debian Crostini,
waktu `blood check`, dan yang gagal. Satu laporan perangkat asli mengubah
label panduan ini dari "teruji di emulasi" jadi "jalan di ChromeOS".
