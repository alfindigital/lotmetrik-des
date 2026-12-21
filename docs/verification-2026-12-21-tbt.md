# Verifikasi TBT beranda + CLS halaman rilis desojk.web.id (21 Des 2026)

Commit `ea7743b7` (subagent, branch perf-tbt -> ff ke `desojk-v3`; main/Netlify tidak disentuh). Deploy produksi `2418ff44` lewat `python _update/build_dist_desojk.py` (895 file) lalu `wrangler pages deploy dist --project-name desojk-web-id --branch main`.

Isi:
- Beranda: `data.js`/`app.js` `defer`; CSS Google Fonts `media=print` dibuka oleh app.js (CSP melarang onload inline) + noscript; init dipecah per langkah dengan `setTimeout(0)` (applyHash tetap terakhir); `app.js?v=305`.
- Rilis: `_update/release_pages.py` `_base_css()` menambah `@font-face` fallback bermetrik (`PJS Fallback`, `JBM Fallback`, size-adjust + ascent/descent override); 23 `rilis/*.html` diregenerasi (hanya CSS).

Cloudflare Observatory (Singapura):

| Halaman | Sebelum | Sesudah |
|---|---|---|
| `/` HP | 80, TBT 516 ms, CLS 0 (test 52908537) | **95**, TBT 239 ms, CLS 0 (test e4adfd5c) |
| `/` desktop | 99 | 98, CLS 0 |
| `/rilis/rilis-juli-2026` HP | belum diukur | 75, TBT 652 ms, CLS 0 (test f33fe0d5) |
| `/rilis/rilis-juli-2026` desktop | belum diukur (CLS lokal 0,12) | 99, CLS 0 |

TBT halaman rilis HP berasal dari pihak ketiga: GA4 gtag (bootup 672 ms, long task 327+278 ms) dan Clarity (284 ms). Skrip situs sendiri ±80 ms. Belum diubah: menunda analytics mengorbankan data kunjungan sangat singkat (keputusan owner). Subagent mencatat penundaan GA4/Clarity di beranda tidak membantu pada ukur lokal.

Regresi deep-link (Playwright, produksi lama vs dist baru, 375 & 1280): `#`, `#panduan`, `#t=ASII`, `#p=2017_P2`, `#f=0` -> 10/10 identik (periode, posisi gulir, modal fakta, pelacak), 0 error.

## Lanjutan: GA4 + Clarity ditunda (keputusan owner 21 Des 2026)

Commit `2c6bed9b`: `analytics.js` tetap memasang antrean `gtag`/`clarity` sejak awal, tetapi skrip GA4 dan Clarity baru diunduh 3 dtk setelah `load`, atau segera saat `pointerdown`/`keydown`/`touchstart`. `scroll` sengaja tidak dipakai karena geser otomatis saat render ikut memicu (uji lokal: skrip termuat di 585 ms). Deploy `13a8c380`.

Produksi (Playwright, 375 px): diam di `/` dan `/rilis/rilis-juli-2026` -> gtag + Clarity dimuat ±3,6 dtk, `g/collect` dan `clarity.ms/collect` terkirim; ketuk layar -> dimuat ±0,95 dtk. 0 error.

Observatory sesudah:

| Halaman | HP | Desktop |
|---|---|---|
| `/` (test 1920f16d) | **99**, TBT 8 ms, CLS 0 | 97 |
| `/rilis/rilis-juli-2026` (test fcbf1f06) | **91**, TBT 0 ms, CLS 0 (sebelumnya 75, TBT 652) | 98 |

Biaya: pengunjung yang pergi < ±3 dtk tanpa menyentuh layar tidak tercatat GA4/Clarity. Cloudflare Web Analytics (beacon terpisah) tetap mencatat mereka.
