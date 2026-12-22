# Dashboard Daftar Efek Syariah (des.lotmetrik.my.id) — Panduan Agent

> Pemilik project adalah NON-CODER. Jelaskan dalam Bahasa Indonesia santai, langkah "ketik ini", tanpa jargon. Laporkan hasil dengan jujur (kalau gagal bilang gagal), verifikasi sebelum klaim selesai.

## Status aktif (9 Okt 2026 — diverifikasi ulang ke live, lihat catatan di bawah)
- **Folder proyek:** `C:\Users\GEEKOM A8\Documents\lotmetrik\produk\des\des-daftar-efek-syariah\` (pindah dari Desktop, Sep 2026) — **situs di ROOT repo ini** (konsolidasi 23 Sep: subfolder `des-flow-tool-v2\` dihapus, dulunya clone kedua repo yang sama).
- **Handoff AI baru:** baca `HANDOFF.md` di folder ini (lokal saja, gitignored). Skill: `.cursor/skills/des-dashboard/SKILL.md` di folder ini juga. `CURSOR-HANDOFF.md` sudah TIDAK ADA — jangan dicari.
- **Versi:** v2.5 LIVE. Cache **`?v=301`** (sama di lokal & live — dicek 9 Okt 2026). Commit konten terakhir: `f7e1bc50` di `lotmetrik-des` (cek `git log -1` untuk HEAD — commit docs tidak mengubah situs).
- **Funnel:** `funnel.js` **v3** (internal, lihat komentar baris 1 file) — delay 5s, circle countdown **10s**, CTA `t.me/lotmetrik`, key sessionStorage **`lotmetrik-tg-funnel-v3`**.
- **Reminder Worker:** **DIHAPUS** di Cloudflare (bukan cuma dimatikan). Update DES pakai kalender + OJK.
- **PENTING — dokumen ini pernah basi 12 commit:** per 4 Agu, angka `?v=`/commit di file ini SUDAH disamakan lagi ke live. Tapi ini bisa basi lagi kapan saja kalau kerja lanjut tanpa update baris ini. **Sebelum percaya angka di atas, cek dulu:** `grep -o '?v=[0-9]*' index.html` (lokal) vs `curl -s https://des.lotmetrik.my.id/ | grep -o 'app.js?v=[0-9]*'` (live). Kalau beda, dokumen ini yang salah, bukan situsnya.
- **Fokus sekarang:** promosi sosmed + pantau GA4/Clarity/GSC — bukan fitur baru.
- **Sinkron:** `git push` `main` di **repo ini** (`lotmetrik-des`) = auto-deploy Netlify. Tiap ubah JS/CSS/data → naikkan `?v=` di `index.html` + loader di `share.js` + `CACHE_V` generator.
- Standar produk: **gratis lead magnet**, bukan one-time sale. JANGAN paywall.

## desojk.web.id (v3, situs kedua — mulai 2 Nov 2026)
- Keputusan owner 2 Nov 2026: **desojk.web.id dan des.lotmetrik.my.id jalan INDEPENDEN masing-masing.** TIDAK ada redirect 301 di antara keduanya; jangan usulkan lagi. desojk tetap "by Lotmetrik" + funnel Telegram, isi lengkap, desain **"Klasik dipoles"** (dipilih owner 2 Nov 2026 dari 3 mockup nyata): palet, huruf, logo, popup, og.png SAMA dengan situs lama (navy + teal, Plus Jakarta Sans + JetBrains Mono); bedanya hanya kotak atas beranda (.hero: angka total, rilis + KEP, masuk/keluar/net, cek status). Versi pertama "Islami geometris" (hijau-emas, serif Fraunces, motif) DITOLAK owner ("jelek banget") - jangan dihidupkan lagi.
- desojk hidup di branch **`desojk-v3`**, des.lotmetrik di `main`. JANGAN merge `desojk-v3` ke `main` (push `main` = Netlify des.lotmetrik berubah jadi desojk).
- Rilis DES baru = update DUA kali: data/Excel di `main` (des.lotmetrik) DAN di `desojk-v3` (lalu deploy Pages di bawah).
- Tampilan diatur **satu file `desojk.css`** (dimuat SETELAH `<style>` bawaan tiap halaman, termasuk semua halaman generator). Ubah desain di file ini, bukan di CSS inline generator. Tiap ubah CSS/JS: naikkan `?v=` (sekarang `303`) di `index.html` + `CACHE_V` generator.
- Domain di generator: `SITE = "https://desojk.web.id"`. `index.html` sekarang UTF-8 (dulu cp1252, judul tampil "�" di live lama).
- Beacon Cloudflare Web Analytics lama (token situs lama) sengaja dilepas dari `index.html`.
- **LIVE 2 Nov 2026** di https://desojk.web.id (Pages `desojk-web-id`, akun `b534acd3…`), diverifikasi: `/`, `/saham/<kode>`, `/rilis/<slug>`, alias 301 rilis, 404 untuk file internal, font + motif termuat di bawah CSP. `_headers` img-src kini mengizinkan `https://www.googletagmanager.com` (piksel GA4 dulu diblokir). des.lotmetrik.my.id sengaja TIDAK dialihkan (keputusan owner: independen).
- Font dari situs sendiri (`fonts/`, bukan Google Fonts): `build_dist_desojk.py` mengganti tautan Google di semua HTML `dist/` dan gagal bila ada yang tertinggal. HTML sumber dan generator memang masih menulis tautan Google; biarkan.
- Jebakan Cloudflare Pages: rewrite `200` ke `:x.html` (gaya Netlify) bikin loop 308. `build_dist_desojk.py` membuangnya otomatis; jangan tambahkan lagi di `dist/_redirects`.
- Deploy: `python _update/generate_saham.py` → `python _update/render_og.py` → `python _update/build_dist_desojk.py` (rakit `dist/` daftar putih + `_redirects` versi Cloudflare + prerender beranda lewat `_update/prerender_home.py`; butuh Playwright Python + Chrome, build gagal bila tidak ada) → `npx wrangler@4 pages deploy dist --project-name desojk-web-id --branch main --commit-dirty=true` (akun Cloudflare utama, proyek Pages parkir desojk dari `Documents/Apps/domain-parking`; **izin owner wajib**).

## Apa ini
Web freebie data Daftar Efek Syariah (DES) OJK 2016–2026, brand **Lotmetrik**. LIVE di https://des.lotmetrik.my.id.

## Deploy & repo
- Repo situs: **`alfindigital/lotmetrik-des`** (publik). Push `main` → Netlify site `lotmetrikdes`.
- Repo arsip: **`alfindigital/des`** (Excel + otomasi). **Tidak ada clone lokal** — folder induk `IDX\` BUKAN git repo; clone ulang dari GitHub kalau perlu.
- v1 lama (`des-flow-tool`) = 301 redirect. Jangan digarap / jangan hapus.
  - Repo lama `alfindigital/des-flow-v1` hilang (404, dicek 28 Okt 2026). Atas ACC owner 28 Okt, folder `des-flow-tool\` (git 2 commit, HEAD `2fdf323`, di-gitignore repo ini) di-push ke repo baru **`alfindigital/des-flow-tool` (privat)**; `origin` di folder itu sudah menunjuk repo baru. Scan gitleaks sebelum push: 0 temuan.

## Struktur penting
- Statis tanpa build: `index.html` + `app.js` + `data.js`. Zero dependency runtime.
- **`saham/`** = 850 halaman SEO (DIGENERATE). **JANGAN edit manual** - ubah `_update/generate_saham.py`, lalu `python _update/generate_saham.py`.
- **`rilis/`** = hub arsip + satu halaman SEO per rilis (DIGENERATE). Ubah `_update/release_pages.py`, lalu jalankan `python _update/generate_saham.py`.
- **Rilis terbaru:** canonical `/rilis/rilis-juli-2026`; alias `/rilis-terbaru`, `/rilis-juli-2026`, `/rilis/juni-2026`, dan `/rilis/rilis-juni-2026` diarahkan 301.
- `share.js` = Bagikan + theme di halaman saham/rilis.
- `analytics.js` = GA4 (`G-KJVN9Z014V`) + Microsoft Clarity (`xrvlyaao2k`). **Jangan pakai inline `<script>`** — CSP `script-src 'self'` + daftar putih memblokir inline. Domain pihak ketiga wajib didaftarkan di `_headers`.
- `_update/` = kit update semester: `parse_des.py`, `build_data.py` (panggil generator), `generate_saham.py`, `render_og.py`, `ojk_excel/`, `fonts/`.
- Pemicu update: `update.bat` ATAU upload Excel ke `_update/ojk_excel/` via GitHub web → Actions.
- Reminder Cloudflare Worker `des-reminder` **DIHAPUS** dari account CF (1 Agu 2026). Folder lokal `des-reminder-worker/` tinggal kerangka kosong (source ikut terhapus). Update DES pakai kalender + OJK.
- Funnel brand: popup Telegram `t.me/lotmetrik` (`funnel.js` v3) — delay 5s, ring countdown 10s, dismiss X/skip/backdrop/Esc. Satu kali per sesi (`lotmetrik-tg-funnel-v3`). Event: `telegram_funnel_*`.
- `_socmed/` di folder ini = kit gambar sosmed **LOKAL SAJA** (sengaja tidak di-git).

## Aturan WAJIB (jangan dilanggar)
- Kriteria Panduan = **POJK 8/2025** (utang bunga →33% bertahap, non-halal <5%). JANGAN kembalikan ke 45%/10%.
- Verdict banner di tracker = fitur inti. Tombol **Profil KODE** mengarah ke `/saham/kode`. Daftar masuk/keluar dashboard = link crawlable ke `/saham/` (klik biasa tetap buka tracker).
- Halaman saham: blok **saham senasib / rilis terbaru** + link ke halaman canonical rilis terbaru wajib dipertahankan (SEO internal linking).
- Copy: **tanpa em-dash**; "agar" bukan "biar"; bulan ditulis penuh; verdict evergreen (tanpa "sejak Jun 2026" yang basi).
- Provenance: CSV pakai tanggal+KEP periode; share bawa disclaimer edukasi. Chart TANPA watermark.
- TIDAK ada (sengaja dihapus): lede home, tombol (i) Lacak, Fakta dekade, Alat gratis lain, panah dropdown search.
- Header: logo bulan-sabit+bintang, "by lotmetrik" ditumpuk di bawah judul.
- Data hanya dari `data.js` / Excel OJK. Gate rekonsiliasi di `build_data.py` — kalau TIDAK COCOK, berhenti.
- Banned words: cuan/pasti naik/beli sekarang/target price/dijamin.
- Warna: teal = naik/masuk, merah = turun/keluar. Angka font mono.
- `/saham/` = hub berbrand (`saham/index.html`, ikut di-regen). JANGAN redirect `/saham/` ke `/` di `_redirects` (Netlify pernah nyasar ke ticker HOME).
- `generate_saham.py` pakai f-string dengan CSS/JS: kurung kurawal literal digandakan `{{ }}`. Hati-hati saat edit template.
