# Lotmetrik DES: Daftar Efek Syariah IDX 2016 sampai 2026

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Dashboard gratis untuk menelusuri riwayat Daftar Efek Syariah (DES) OJK. Cocok untuk investor saham syariah yang ingin tahu kapan sebuah saham masuk atau keluar daftar, dan sudah berapa periode konsisten syariah.

**Coba langsung: https://des.lotmetrik.my.id**

Cabang `desojk-v3` ini adalah sumber situs kedua, https://desojk.web.id.

## Yang bisa dilakukan

- Melacak satu saham lewat kode (misalnya BRPT atau ASII) dan melihat statusnya sekarang beserta riwayat per periode.
- Melihat grafik jumlah saham syariah per periode (mode Total dan Net).
- Memilih satu periode rilis OJK dan melihat daftar saham yang keluar serta yang masuk.
- Membuka halaman profil per saham (folder `saham/`) dan halaman per rilis (folder `rilis/`), bisa dibagikan lewat tombol Bagikan.
- Ganti tema terang atau terminal, dan membuka panduan kriteria syariah di dalam aplikasi.

Data mencakup 22 periode rilis, dari 1 Jun 2016 sampai 1 Des 2026 (639 saham pada rilis terakhir), bersumber dari publikasi resmi OJK.

## Cara menjalankan di komputer sendiri

Situs ini statis, tanpa build dan tanpa dependensi. Cukup buka lewat server lokal:

```bash
git clone https://github.com/alfindigital/lotmetrik-des.git
cd lotmetrik-des
python -m http.server 8000
```

Lalu buka http://localhost:8000.

## Memperbarui data tiap rilis OJK

Halaman `saham/` dan `rilis/` dibuat otomatis oleh skrip Python di `_update/`. Langkah lengkap ada di [`_update/CARA-UPDATE.md`](_update/CARA-UPDATE.md). Mengunggah file Excel OJK baru ke `_update/ojk_excel/` menjalankan workflow GitHub Actions `Update DES data`.

## Catatan privasi

Situs memakai Google Analytics (GA4) dan Microsoft Clarity untuk statistik pengunjung (lihat `analytics.js`).

## Catatan

Ini alat bantu informasi data, bukan saran investasi. Selalu cek daftar resmi di situs OJK sebelum mengambil keputusan.

## Lisensi

[MIT](LICENSE)
