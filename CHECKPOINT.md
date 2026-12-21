<!-- ai-hub-checkpoint project=lotmetrik-des -->
## lotmetrik-des - desojk.web.id: layout shift beranda dihilangkan, skor HP 57 -> 80
- Waktu: 2026-12-21T03:28:56Z | Status pekerjaan: VERIFIED | Commit: bcf9c22b
- Record: checkpoints/events/2026-12/lotmetrik-des-4c4e4ad2c6025ed28c39ddead3cb9332.md | Memory: terkirim ke Hindsight

Bagian dari evaluasi Astro vs perf (owner 20-21 Des 2026; keputusan: tidak migrasi massal ke Astro). Observatory: CLS 0,69 di section#grafik karena kotak beranda diisi app.js tanpa ruang cadangan. Subagent Sonnet 5.5 (effort low) membuat 388a84dc di desojk-v3 (hanya desojk.css +17 baris min-height/aspect-ratio, selector hanya di beranda; diverifikasi orkestrator). Build build_dist_desojk.py (895 file, tanpa generate ulang data) lalu deploy produksi 332ba53b atas arahan owner 'kamu aja yang lakukan semua'. Branch main / Netlify des.lotmetrik tidak disentuh; desojk-v3 di-push. Observatory sesudah: HP 80, desktop 99, CLS 0; TBT 516 ms tetap. E2E 6/6 tanpa error/overflow.

- Bukti: docs/verification-2026-12-21-cls.md
- Agent sebelumnya: Claude Code
- Repo: C:\Users\GEEKOM A8\Documents\lotmetrik\produk\des\des-daftar-efek-syariah (branch desojk-v3, HEAD bcf9c22b2abf)
- Kondisi: desojk.web.id live dari desojk-v3 (388a84dc, deploy 332ba53b); branch sinkron origin di bcf9c22b.
- Langkah lanjut:
  - Bila mau lanjut perf: defer data.js/app.js lalu ukur Observatory zona desojk.web.id
- Cara verifikasi:
  - curl -s https://desojk.web.id/desojk.css | grep -c 'ruang cadangan'
  - git -C Documents/lotmetrik/produk/des/des-daftar-efek-syariah log -1 desojk-v3

