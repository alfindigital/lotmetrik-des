# Checkpoint lotmetrik-des — 15 November 2026

**desojk.web.id v3 'Klasik dipoles' live dari branch desojk-v3**

Status: VERIFIED. Commit sumber: `51ed30f5` (branch `desojk-v3`).

## Kondisi
desojk.web.id live (Pages desojk-web-id) dengan desain 'Klasik dipoles' pilihan owner: palet/huruf/logo/popup/og situs lama + kotak atas beranda (622 saham, rilis + KEP, masuk/keluar/net, cek status). Ikon Telegram footer ke t.me/lotmetrik?direct (grep live 15 Nov: ada). Commit ad681bbd + 51ed30f5 di origin/desojk-v3.

## Selesai
- Desain hijau-emas versi pertama dibuang (ditolak owner).
- Diuji beranda, /saham/hrta, /rilis/rilis-juli-2026, alias /rilis-terbaru, 404 file internal; desktop, HP, tema malam.
- des.lotmetrik.my.id (branch main, Netlify) tidak disentuh.

## Sisa / batas bukti
- Tidak ada pekerjaan wajib tersisa.

## Langkah lanjut
- desojk hidup di branch desojk-v3; JANGAN merge ke main (push main = Netlify des.lotmetrik berubah jadi desojk). Ini disengaja, bukan pekerjaan tertunda.
- Rilis DES baru = update di main DAN desojk-v3, lalu deploy Pages desojk (izin owner): generate_saham.py -> render_og.py -> build_dist_desojk.py -> wrangler pages deploy dist --project-name desojk-web-id.
- Ubah tampilan hanya di desojk.css; naikkan ?v= dan CACHE_V.

## Cara verifikasi
- `curl -s https://desojk.web.id/ | grep -c 'lotmetrik?direct'`
- `git -C 'Documents/IDX/des-daftar-efek-syariah' status -sb  # desojk-v3...origin/desojk-v3`

## Tangga checkpoint
Anak tangga 0 (live 200, grep footer) dan 1 (commit di origin/desojk-v3) lolos. 2 sengaja tidak dijalankan: AGENTS.md proyek melarang merge desojk-v3 ke main. 3 sudah dijalankan fork 2 Nov; tidak deploy ulang.

Record immutable lintas-AI: `~/.agents/checkpoints/events/2026-11/lotmetrik-des-*.md` (tercatat 15 Nov 2026).
