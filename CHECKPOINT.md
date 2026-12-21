<!-- ai-hub-checkpoint project=lotmetrik-des -->
## lotmetrik-des - desojk.web.id: GA4 + Clarity ditunda 3 dtk, halaman rilis HP 75->91, beranda 99
- Waktu: 2026-12-21T08:02:30Z | Status pekerjaan: VERIFIED | Commit: 1537f68b
- Record: checkpoints/events/2026-12/lotmetrik-des-832a5661a5ec5af1ba928bc6628cb010.md | Memory: terkirim ke Hindsight

Keputusan owner 21 Des 2026 ('ya setelah beberapa detik aja'): analytics.js (dipakai semua halaman desojk) memuat skrip GA4 + Clarity 3 dtk setelah load atau saat pointerdown/keydown/touchstart; antrean gtag/clarity tetap aktif sejak awal. scroll tidak dipakai karena geser otomatis saat render memicunya. Commit 2c6bed9b, deploy 13a8c380. Produksi: collect GA4 + Clarity tetap terkirim (±3,6 dtk diam, ±0,95 dtk saat ketuk). Observatory: / HP 99 TBT 8 ms; /rilis/rilis-juli-2026 HP 91 TBT 0 (dari 75/652). Biaya: kunjungan < ±3 dtk tanpa sentuhan tidak tercatat GA4/Clarity (Cloudflare Web Analytics tetap).

- Bukti: docs/verification-2026-12-21-tbt.md
- Agent sebelumnya: Claude Code
- Repo: C:\Users\GEEKOM A8\Documents\lotmetrik\produk\des\des-daftar-efek-syariah (branch desojk-v3, HEAD 1537f68b1f7f)
- Kondisi: desojk.web.id live dari desojk-v3 1537f68b.
- Menunggu keputusan owner:
  - Tunda GA4/Clarity 3 dtk (21 Des 2026).
- Langkah lanjut:
  - Tidak ada.
- Cara verifikasi:
  - Observatory zona ef25ef11: / dan /rilis/rilis-juli-2026

