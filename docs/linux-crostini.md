# Linux di Chromebook (Crostini)

Crostini menjalankan container Debian di dalam ChromeOS. Ini jalur resmi
untuk terminal, VS Code, git, Python, dan tools Linux lain — tanpa
developer mode dan tanpa mematikan verified boot.

## Aktifkan

Settings > Advanced > Developers > Linux development environment > Turn on.
Ikuti wizard-nya; alokasikan disk secukupnya (bisa diubah lagi nanti).

## Yang perlu diketahui

- File Linux terpisah dari file ChromeOS. Akses lewat Files > Linux files,
  atau bagikan folder ChromeOS ke Linux dengan klik kanan > Share with Linux.
- Aplikasi GUI Linux muncul di launcher seperti aplikasi biasa.
- USB dan perangkat eksternal tertentu perlu izin eksplisit di
  Settings > Advanced > Developers > Linux > Manage USB devices.
- Matikan lagi dari menu yang sama bila tidak dipakai; menghapus Linux
  menghapus seluruh container dan datanya.

## Developer mode? Hampir tidak pernah perlu

Developer mode mematikan verified boot dan menurunkan keamanan device.
Untuk coding, Crostini cukup. Jangan aktifkan developer mode hanya karena
tutorial lama menyuruhnya.
