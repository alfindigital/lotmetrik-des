# Verifikasi CLS desojk.web.id (21 Des 2026)

Commit `388a84dc` di branch `desojk-v3` (hanya `desojk.css`, +17 baris tinggi cadangan untuk `.hero-delta`, `#heroMetrics`, `#chartHost` aspect-ratio 1000/380, `#timeline`, `#pSumRow`, `.io-cols`; selector ini hanya ada di beranda). Deploy produksi `332ba53b` lewat `python _update/build_dist_desojk.py` (895 file) lalu `wrangler pages deploy dist --project-name desojk-web-id --branch main`. Branch main / Netlify des.lotmetrik tidak disentuh. Data tidak di-generate ulang (generate_saham/render_og tidak perlu: hanya CSS berubah).

Penyebab: kotak beranda diisi `app.js` setelah `data.js` datang tanpa ruang cadangan; saat JS telat, `#grafik`, `#periode`, dan footer melompat. Reproduksi lokal dengan JS ditunda 3 dtk: CLS 0,682 (375 px) / 0,538 (1280 px) -> 0,0008 / 0,0004.

Cloudflare Observatory (Singapura, `desojk.web.id/`):

| | HP | Desktop | CLS HP | TBT HP |
|---|---|---|---|---|
| Sebelum (test cd315600) | 57 | 74 | 0,69 | 443 ms |
| Sesudah (test 52908537) | 80 | 99 | 0 | 516 ms |

E2E Playwright Chrome produksi: `/`, `/saham/asii`, `/rilis/rilis-juli-2026` x 1280/375 px, 0 error konsol, 0 overflow, grafik beranda ter-render. HTTP 200 untuk ketiganya, `/rilis-terbaru` 301.

Sisa (bukan regresi): TBT HP ±0,5 dtk (kandidat: `defer` pada data.js/app.js, CSS Google Fonts render-blocking). `/rilis/rilis-juli-2026` 1280 px CLS ±0,10 karena swap font pada blok DETAILS dan chip, sudah ada sebelumnya.
