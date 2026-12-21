# -*- coding: utf-8 -*-
"""
prerender_home.py - isi kontainer beranda dist/index.html dengan hasil render app.js (gaya SSG).

Kenapa: app.js mengisi hero, grafik, timeline, daftar masuk/keluar, dan Panduan dari data.js di browser.
Bot tanpa JS (Googlebot awal, GPTBot, ClaudeBot) hanya melihat kerangka kosong. Skrip ini membuka dist/ di Chrome
headless, menunggu app.js selesai, lalu menyalin isi kontainer yang SUDAH dirender ke dist/index.html.
Logika render tidak diduplikasi: yang jadi sumber tetap app.js. Di browser pengguna app.js tetap berjalan
dan menimpa kontainer yang sama dengan isi yang sama (semua render pakai innerHTML/textContent, idempoten).

Yang dibekukan hanya kontainer di PRERENDER_IDS (keadaan bawaan: tanpa hash, localStorage kosong).
Modal, toast, funnel (lm-tg-*), tooltip grafik, hasil pelacak, dan tema tidak ikut.

Butuh: Python playwright + Google Chrome (channel "chrome"). Kalau tidak ada, build GAGAL (tidak diam-diam lewat).
Dipanggil dari build_dist_desojk.py; bisa juga dijalankan sendiri:  python _update/prerender_home.py
"""
import functools
import http.server
import os
import re
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIST = os.path.join(ROOT, "dist")

# id kontainer yang isinya diambil dari DOM hasil render
PRERENDER_IDS = [
    "heroEyebrow", "heroNum", "heroDelta", "heroMetrics",
    "chartHost", "chartSR",
    "timeline", "periodSelect", "pSumRow",
    "cntOut", "ioListOut", "cntIn", "ioListIn",
    "panduanPage", "footYear",
]
# atribut `disabled` tombol panah periode ikut keadaan bawaan
DISABLED_IDS = ["pPrev", "pNext"]

COLLECT_JS = """
(ids) => {
  const out = {};
  const sel = document.getElementById('periodSelect');
  if (sel) Array.from(sel.options).forEach(o => { if (o.selected) o.setAttribute('selected', ''); else o.removeAttribute('selected'); });
  for (const id of ids) { const e = document.getElementById(id); out[id] = e ? e.innerHTML : null; }
  return out;
}
"""


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def _serve(directory):
    handler = functools.partial(_Quiet, directory=directory)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def _find_element(html, eid):
    """(start_inner, end_inner, open_tag_start, open_tag_end) untuk elemen ber-id; tag sama bersarang dihitung."""
    m = re.search(r'<(\w+)\b[^>]*\sid="%s"[^>]*>' % re.escape(eid), html)
    if not m:
        raise RuntimeError(f"id #{eid} tidak ada di index.html")
    tag = m.group(1)
    depth, pos = 1, m.end()
    tok = re.compile(r"<(/?)%s\b[^>]*>" % tag)
    while depth:
        t = tok.search(html, pos)
        if not t:
            raise RuntimeError(f"penutup </{tag}> untuk #{eid} tidak ketemu")
        depth += -1 if t.group(1) else 1
        pos = t.end()
        last = t
    return m.end(), last.start(), m.start(), m.end()


def _browser_error(msg):
    sys.exit(
        "[GAGAL] prerender beranda tidak bisa jalan: " + msg + "\n"
        "        Butuh: `pip install playwright` dan Google Chrome terpasang (channel 'chrome').\n"
        "        Build sengaja dihentikan agar dist tidak terbit tanpa isi beranda statis."
    )


def render_snapshot(dist=DIST):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        _browser_error(f"modul playwright tidak ada ({e})")
    srv = _serve(dist)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    try:
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch(channel="chrome", headless=True)
            except Exception as e:  # Chrome tidak terpasang / tidak bisa start
                _browser_error(f"Chrome tidak bisa dijalankan ({str(e).splitlines()[0]})")
            ctx = browser.new_context(viewport={"width": 1280, "height": 900}, locale="id-ID")
            # hanya situs lokal: tanpa font/analytics luar supaya hasil deterministik
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
            page = ctx.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url, wait_until="load")
            # init app.js berantai setTimeout: applyHash terakhir -> setPeriod menandai satu tl-box aktif
            page.wait_for_selector("#timeline .tl-box.active", timeout=15000)
            page.wait_for_selector("#panduanPage .wrap", state="attached", timeout=15000)
            page.wait_for_function("document.querySelectorAll('#ioListIn a, #ioListIn .io-empty').length > 0")
            if page.evaluate("location.hash") != "":
                raise RuntimeError("snapshot harus diambil tanpa hash")
            data = page.evaluate(COLLECT_JS, PRERENDER_IDS)
            disabled = page.evaluate(
                "(ids) => ids.filter(i => document.getElementById(i).disabled)", DISABLED_IDS)
            browser.close()
    finally:
        srv.shutdown()
    if errors:
        sys.exit(f"[GAGAL] error JS saat prerender: {errors}")
    empty = [k for k, v in data.items() if not v]
    if empty:
        sys.exit(f"[GAGAL] kontainer hasil render kosong: {empty}")
    return data, disabled


def apply_snapshot(html, data, disabled):
    # ganti dari belakang ke depan supaya offset elemen lain tidak bergeser
    edits = []
    for eid, inner in data.items():
        s, e, _, _ = _find_element(html, eid)
        edits.append((s, e, inner))
    for eid in disabled:
        _, _, ts, te = _find_element(html, eid)
        tag = html[ts:te]
        if " disabled" not in tag:
            edits.append((te - 1, te - 1, " disabled"))
    for s, e, rep in sorted(edits, key=lambda x: x[0], reverse=True):
        html = html[:s] + rep + html[e:]
    return html


def main(dist=DIST):
    path = os.path.join(dist, "index.html")
    with open(path, encoding="utf-8", newline="") as f:
        html = f.read()
    data, disabled = render_snapshot(dist)
    html2 = apply_snapshot(html, data, disabled)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(html2)
    words = len(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", html2)).split())
    print(f"[OK] prerender beranda: {len(data)} kontainer diisi, ~{words} kata di HTML mentah")


if __name__ == "__main__":
    main()
