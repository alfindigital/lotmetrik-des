# Verifikasi prerender beranda desojk.web.id (21 Des 2026)

Branch `prerender-home` (dari `desojk-v3`, belum merge/deploy). `python _update/build_dist_desojk.py` sekarang memanggil `_update/prerender_home.py`: dist/index.html dibuka di Chrome headless (Playwright python, channel chrome), app.js dibiarkan selesai render, lalu isi 15 kontainer (hero, grafik, tabel SR grafik, timeline, select periode, ringkasan periode, daftar masuk/keluar + hitungan, Panduan, tahun footer) disalin ke index.html. Tidak ada logika render yang diduplikasi. Playwright/Chrome tidak ada = build GAGAL dengan pesan jelas. app.js tidak diubah: semua fungsi render memakai innerHTML/textContent (idempoten), listener dipasang sekali.

- Kata di HTML mentah beranda (tanpa script/style/noscript/tag): 46 -> 1284 (90 di antaranya Panduan yang tersembunyi sampai dibuka). Rilis Desember 2026: 46 saham masuk + 29 keluar ada di HTML mentah. HTML 40,5 KB -> 84,7 KB (gzip 10,3 -> 17,6 KB).
- Playwright (CSP produksi dipasang), 375 dan 1280 px, 5 keadaan (`/`, `#panduan`, `#t=ASII`, `#p=2017_P2`, `#f=0`): sebelum vs sesudah identik (SVG 1 + 22 hit, 22 kotak timeline, 22 opsi, 29 keluar / 46 masuk, 0 id ganda, periode aktif, pelacak, modal, panduan, gulir), 0 error konsol.
- Lighthouse mobile lokal (3 run, median, server gzip): CLS 0,0004 -> 0; FCP/LCP 1007 -> 1423 ms (naik konsisten ±0,4 dtk, simulasi 4x CPU + HTML lebih besar); TBT sangat berisik di mesin ini (sebelum 211-1490, sesudah 709-1211), median 758 -> 1114 ms tidak bisa dibedakan dari noise. Perlu ukur ulang di Cloudflare Observatory.

## Produksi (orkestrator, 21 Des 2026)

ff `prerender-home` -> `desojk-v3`, build `python _update/build_dist_desojk.py` (prerender 15 kontainer, ~1284 kata), deploy `cab0ac62`. Deep-link produksi (`#`, `#panduan`, `#t=ASII`, `#f=0`) sama dengan sebelum.

Cloudflare Observatory `desojk.web.id/` (test 7160d1ed) dibanding sebelum prerender (test 1920f16d):

| | Sebelum | Sesudah |
|---|---|---|
| HP skor / LCP / TBT / CLS | 99 / 1764 ms / 8 ms / 0 | 98 / 1943 ms / 20 ms / 0 |
| Desktop skor | 97 | 96 |

Keputusan orkestrator: dipertahankan. Kenaikan LCP ±0,18 dtk (jauh di bawah ambang Good 2,5 dtk) ditukar dengan HTML mentah 46 -> ±1284 kata (daftar saham masuk/keluar rilis terbaru terbaca bot). Kenaikan 0,4 dtk di Lighthouse lokal tidak terlihat sebesar itu di produksi.
