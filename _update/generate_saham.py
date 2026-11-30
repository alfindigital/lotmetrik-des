# -*- coding: utf-8 -*-
"""
generate_saham.py - Buat halaman SEO /saham/KODE.html dari data.js + sitemap.xml.

Setiap saham unik dapat 1 halaman statis (jawab "apakah KODE syariah?" untuk Google).
Dipanggil otomatis dari build_data.py / update.bat / GitHub Action.

Jalankan:  python _update/generate_saham.py
"""
from __future__ import annotations

import json
import os
import sys

from release_pages import public_label

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_JS = os.path.join(ROOT, "data.js")
SAHAM_DIR = os.path.join(ROOT, "saham")
SITEMAP = os.path.join(ROOT, "sitemap.xml")
SITE = "https://desojk.web.id"
CACHE_V = "303"


def die(msg: str) -> None:
    print("\n[GAGAL] " + msg)
    sys.exit(1)


def esc(s: str) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def load_des() -> dict:
    if not os.path.exists(DATA_JS):
        die(f"data.js tidak ada di {DATA_JS}")
    raw = open(DATA_JS, encoding="utf-8").read()
    try:
        return json.loads(raw[raw.index("{") : raw.rindex("}") + 1])
    except Exception as e:
        die(f"data.js tidak bisa dibaca: {e}")


MONTH_ID = {
    "Jan": "Januari",
    "Feb": "Februari",
    "Mar": "Maret",
    "Apr": "April",
    "Mei": "Mei",
    "May": "Mei",
    "Jun": "Juni",
    "Jul": "Juli",
    "Agu": "Agustus",
    "Aug": "Agustus",
    "Sep": "September",
    "Okt": "Oktober",
    "Oct": "Oktober",
    "Nov": "November",
    "Des": "Desember",
    "Dec": "Desember",
}


def short_label(date: str) -> str:
    # "1 Jun 2026" -> "Juni 2026" (bulan penuh Bahasa Indonesia)
    p = date.split()
    if len(p) < 3:
        return date
    mon = MONTH_ID.get(p[1], p[1])
    return f"{mon} {p[2]}"


MONTH_NUM = {
    "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04", "Mei": "05", "May": "05",
    "Jun": "06", "Jul": "07", "Agu": "08", "Aug": "08", "Sep": "09",
    "Okt": "10", "Oct": "10", "Nov": "11", "Des": "12", "Dec": "12",
}


def iso_date(date: str) -> str:
    # "1 Jun 2026" -> "2026-06-01" (untuk schema.org / sitemap lastmod)
    p = date.split()
    if len(p) < 3 or p[1] not in MONTH_NUM:
        return date
    return f"{p[2]}-{MONTH_NUM[p[1]]}-{p[0].zfill(2)}"


def since_index(bits: str) -> int:
    """Indeks rilis pertama status terkini (blok akhir yang sama)."""
    cur = bits[-1]
    i = len(bits) - 1
    while i > 0 and bits[i - 1] == cur:
        i -= 1
    return i


def summarize_on_periods(on_idxs: list[int], meta: list) -> str:
    """Ringkas periode on-DES: daftar pendek, atau rentang/blok jika banyak."""
    if not on_idxs:
        return ""
    labs = [public_label(meta[i]) for i in on_idxs]
    if len(labs) <= 4:
        if len(labs) == 1:
            return f"pada rilis {labs[0]}"
        if len(labs) == 2:
            return f"pada rilis {labs[0]} dan {labs[1]}"
        return "pada rilis " + ", ".join(labs[:-1]) + f", dan {labs[-1]}"

    # Gabungkan indeks beruntun jadi blok
    blocks: list[tuple[int, int]] = []
    start = prev = on_idxs[0]
    for i in on_idxs[1:]:
        if i == prev + 1:
            prev = i
            continue
        blocks.append((start, prev))
        start = prev = i
    blocks.append((start, prev))

    if len(blocks) == 1:
        a, b = blocks[0]
        return (
            f"dari {public_label(meta[a])} sampai {public_label(meta[b])}"
        )
    if len(blocks) <= 3:
        parts = []
        for a, b in blocks:
            if a == b:
                parts.append(public_label(meta[a]))
            else:
                parts.append(
                    f"{public_label(meta[a])} sampai {public_label(meta[b])}"
                )
        if len(parts) == 2:
            return f"antara {parts[0]}, lalu {parts[1]}"
        return "antara " + "; ".join(parts)

    a0, b0 = blocks[0]
    aL, bL = blocks[-1]
    return (
        f"antara {public_label(meta[a0])} sampai {public_label(meta[bL])} "
        f"({len(on_idxs)} rilis, {len(blocks)} babak)"
    )


def last_transition(bits: str, meta: list, to_on: bool) -> str | None:
    """Label rilis terakhir masuk (0->1) atau keluar (1->0)."""
    target_prev, target_cur = ("0", "1") if to_on else ("1", "0")
    for i in range(len(bits) - 1, 0, -1):
        if bits[i] == target_cur and bits[i - 1] == target_prev:
            return public_label(meta[i])
    if to_on and bits[0] == "1":
        return public_label(meta[0])
    return None


def compute_deltas(present: dict[str, str]) -> tuple[list[str], list[str]]:
    """Saham masuk/keluar di rilis terakhir (dibanding rilis sebelumnya)."""
    entered: list[str] = []
    exited: list[str] = []
    for code, bits in present.items():
        if len(bits) < 2:
            continue
        if bits[-1] == "1" and bits[-2] == "0":
            entered.append(code)
        elif bits[-1] == "0" and bits[-2] == "1":
            exited.append(code)
    return sorted(entered), sorted(exited)


def related_block_html(
    code: str,
    bits: str,
    present: dict[str, str],
    names: dict,
    entered: list[str],
    exited: list[str],
    latest_release_url: str,
) -> str:
    """Blok link internal ke saham senasib + pintu ke /rilis-terbaru."""
    limit = 8
    peers: list[str] = []
    title = "Saham lain dengan status serupa"
    kind = "in" if bits[-1] == "1" else "out"

    if code in entered:
        peers = [c for c in entered if c != code][:limit]
        title = "Saham lain yang masuk di rilis terbaru"
        kind = "in"
    elif code in exited:
        peers = [c for c in exited if c != code][:limit]
        title = "Saham lain yang keluar di rilis terbaru"
        kind = "out"
    else:
        same = sorted(c for c, b in present.items() if b[-1] == bits[-1] and c != code)
        if same:
            after = [c for c in same if c > code]
            before = [c for c in same if c < code]
            peers = before[-4:] + after[:4]
            if len(peers) < limit:
                for c in list(reversed(before[:-4])) + after[4:]:
                    if len(peers) >= limit:
                        break
                    if c not in peers:
                        peers.append(c)
            peers = peers[:limit]

    more = (
        f'<p class="more"><a href="{latest_release_url}">'
        "Lihat semua masuk &amp; keluar pada rilis terbaru →</a></p>"
    )
    if not peers:
        return (
            f'<section class="related" aria-label="Rilis terkait">{more}</section>'
        )

    links = "".join(
        f'<a class="tk-link {kind}" href="/saham/{c.lower()}" '
        f'title="{esc(names.get(c) or c)}">{esc(c)}</a>'
        for c in peers
    )
    return (
        f'<section class="related" aria-label="{esc(title)}">'
        f"<h2>{esc(title)}</h2>"
        f'<div class="links">{links}</div>'
        f"{more}</section>"
    )


def page_html(
    code: str,
    name: str,
    bits: str,
    meta: list,
    related_html: str = "",
) -> str:
    N = len(meta)
    in_now = bits[-1] == "1"
    count = bits.count("1")
    runs = 0
    prev = "0"
    for ch in bits:
        if ch == "1" and prev == "0":
            runs += 1
        prev = ch
    enters = runs - (1 if bits[0] == "1" else 0)
    exits = 0
    for i in range(1, N):
        if bits[i] == "0" and bits[i - 1] == "1":
            exits += 1

    si = since_index(bits)
    since = public_label(meta[si])
    first_lab = public_label(meta[0])
    last = meta[-1]
    first_y = meta[0]["date"].split()[-1]
    last_y = last["date"].split()[-1]
    url = f"{SITE}/saham/{code.lower()}"

    survivor = count == N
    newcomer = count == 1 and in_now
    one_hit = count == 1 and not in_now
    comeback = runs >= 2

    chips = []
    if survivor:
        chips.append('<span class="chip star">Setia</span>')
    elif newcomer:
        chips.append('<span class="chip">Pendatang baru</span>')
    elif one_hit:
        chips.append('<span class="chip out">1 Time</span>')
    elif comeback:
        chips.append(f'<span class="chip">Comeback {runs} babak</span>')
    chips_html = ('<div class="chips">' + "".join(chips) + "</div>") if chips else ""

    dots = []
    on_periods = []
    on_idxs: list[int] = []
    for i in range(N):
        on = bits[i] == "1"
        lab = public_label(meta[i])
        tip = f"{lab}: {'ada' if on else 'tidak'}"
        dots.append(
            f'<span class="dot{" on" if on else ""}" title="{esc(tip)}"></span>'
        )
        if on:
            on_periods.append(lab)
            on_idxs.append(i)
    dots_html = "".join(dots)
    aria_dots = (
        f"{code} ada di daftar pada: {', '.join(on_periods)}"
        if on_periods
        else f"{code} tidak pernah ada di daftar dalam rentang data"
    )

    if in_now:
        verdict = "SYARIAH"
        verdict_cls = "in"
        status_line = "Di Daftar Efek Syariah OJK terbaru"
        status_word = "syariah"
        og_desc = (
            f"{code} ({name}) SYARIAH di Daftar Efek Syariah OJK. "
            f"Tercatat {count} dari {N} rilis."
        )
    elif count == 0:
        verdict = "TIDAK SYARIAH"
        verdict_cls = "out"
        status_line = "Belum pernah masuk Daftar Efek Syariah OJK"
        status_word = "tidak syariah"
        og_desc = (
            f"{code} ({name}) TIDAK SYARIAH di Daftar Efek Syariah OJK. "
            f"Belum pernah tercatat dalam {N} rilis data."
        )
    else:
        verdict = "TIDAK SYARIAH"
        verdict_cls = "out"
        status_line = "Di luar Daftar Efek Syariah OJK terbaru"
        status_word = "tidak syariah"
        og_desc = (
            f"{code} ({name}) TIDAK SYARIAH di Daftar Efek Syariah OJK. "
            f"Pernah tercatat {count} dari {N} rilis."
        )

    last_in = last_transition(bits, meta, True)
    last_out = last_transition(bits, meta, False)
    when_on = summarize_on_periods(on_idxs, meta)

    if count == 0:
        seo_blurb = (
            f"{code} ({name}) saat ini berstatus {status_word}. "
            f"Emiten ini belum pernah tercatat di Daftar Efek Syariah OJK "
            f"pada {N} rilis data sejak {first_lab}."
        )
    else:
        parts = [
            f"{code} ({name}) saat ini berstatus {status_word}.",
            f"Tercatat di Daftar Efek Syariah OJK pada {count} dari {N} rilis",
        ]
        if when_on:
            parts[-1] += f", {when_on}."
        else:
            parts[-1] += "."
        move = []
        if enters:
            move.append(f"masuk {enters}x" + (f" (terakhir {last_in})" if last_in else ""))
        if exits:
            move.append(f"keluar {exits}x" + (f" (terakhir {last_out})" if last_out else ""))
        if move:
            parts.append("Riwayat: " + ", ".join(move) + ".")
        elif survivor:
            parts.append(f"Ada di semua rilis sejak {first_lab}, tanpa pernah keluar.")
        seo_blurb = " ".join(parts)

    if in_now:
        share_text = (
            f"{code} ({name}) saat ini berstatus SYARIAH. "
            f"Terdaftar di Daftar Efek Syariah OJK. "
            f"Cek: {SITE}/saham/{code.lower()}"
        )
    else:
        share_text = (
            f"{code} ({name}) saat ini berstatus TIDAK SYARIAH. "
            f"Tidak ada di Daftar Efek Syariah OJK saat ini. "
            f"Cek: {SITE}/saham/{code.lower()}"
        )
    pct = round(100 * count / N) if N else 0
    title = f"Apakah {code} syariah? · DES OJK · Lotmetrik"
    h1 = f"Apakah {esc(code)} ({esc(name)}) masuk Daftar Efek Syariah?"
    vic = (
        "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.4' "
        "stroke-linecap='round' stroke-linejoin='round'><path d='M5 13l4 4L19 7'/></svg>"
        if in_now
        else "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.4' "
        "stroke-linecap='round'><path d='M6 6l12 12M18 6L6 18'/></svg>"
    )

    faq_question = f"Apakah {code} ({name}) masuk Daftar Efek Syariah?"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": title,
                "url": url,
                "description": og_desc,
                "inLanguage": "id-ID",
                "isPartOf": {"@type": "WebSite", "name": "Daftar Efek Syariah", "url": SITE + "/"},
                "about": {"@type": "Corporation", "name": name, "tickerSymbol": code},
                "dateModified": iso_date(last["date"]),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Daftar Efek Syariah", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": code, "item": url},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": faq_question,
                        "acceptedAnswer": {"@type": "Answer", "text": seo_blurb},
                    }
                ],
            },
        ],
    }

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script src="/analytics.js" defer></script>
<title>{esc(title)}</title>
<meta name="description" content="{esc(og_desc)}">
<meta name="theme-color" content="#0B1F3A">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Lotmetrik">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(og_desc)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=JetBrains+Mono:wght@600;700&display=swap">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
:root{{--navy:#0B1F3A;--teal:#0F9488;--teal-text:#0D7A70;--teal-soft:rgba(20,184,166,.12);
  --red:#DC2626;--red-text:#B91C1C;--red-soft:rgba(239,68,68,.10);
  --amber:#D97706;--amber-soft:rgba(245,158,11,.14);
  --off:#F5F7FA;--muted:#5F7186;--secondary:#44566B;--border:#D7DEE7;--border-strong:#B9C4D2;--white:#fff;--surface:#fff;
  --mono:'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace;
  --sans:'Plus Jakarta Sans',ui-sans-serif,system-ui,sans-serif}}
[data-theme="terminal"]{{--off:#0B1F3A;--white:#122A4A;--surface:#122A4A;--navy:#F5F7FA;
  --muted:#B9C4D2;--secondary:#EAEEF3;--border:#284B76;--border-strong:#3A5E8C;
  --teal:#2DD4BF;--teal-text:#5EEAD4;--teal-soft:rgba(45,212,191,.18);
  --red:#FCA5A5;--red-text:#FCA5A5;--red-soft:rgba(248,113,113,.18);
  --amber:#FBBF24;--amber-soft:rgba(251,191,36,.20)}}
*{{box-sizing:border-box}}
html,body{{height:100%}}
body{{margin:0;min-height:100vh;display:flex;flex-direction:column;font-family:var(--sans);background:var(--off);color:var(--navy);
  -webkit-font-smoothing:antialiased;line-height:1.5}}
a{{color:var(--teal);font-weight:600;text-decoration:none}}
a:hover{{text-decoration:underline}}
:focus{{outline:none}}
:focus-visible{{outline:2px solid var(--teal-text);outline-offset:3px}}
.icon-btn:focus-visible,.pg-back:focus-visible,.btn:focus-visible,.foot .soc:focus-visible{{outline:2px solid var(--teal-text);outline-offset:3px}}
::selection{{background:rgba(20,184,166,.22);color:var(--navy)}}
[data-theme="terminal"] ::selection{{background:rgba(45,212,191,.35);color:#F5F7FA}}
.wrap{{flex:1;display:flex;flex-direction:column;width:100%;max-width:1180px;margin:0 auto;padding:18px 18px 24px;box-sizing:border-box}}
.top{{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:18px}}
.brand{{display:inline-flex;align-items:center;gap:10px;color:inherit;text-decoration:none;min-width:0}}
.brand:hover{{text-decoration:none}}
.brand-ic{{width:36px;height:36px;border-radius:8px;background:#0B1F3A;display:grid;place-items:center;flex:none;border:1px solid var(--border)}}
.brand-ic svg{{width:22px;height:22px}}
.wm{{display:block;font-weight:800;font-size:13px;letter-spacing:-.02em;line-height:1.15}}
.by{{display:block;font-size:11px;font-weight:600;color:var(--muted);letter-spacing:.04em;text-transform:lowercase}}
.nav-act{{display:flex;align-items:center;gap:8px;flex:none}}
.icon-btn{{background:var(--surface);border:1px solid var(--border);width:36px;height:36px;border-radius:8px;
  display:grid;place-items:center;color:var(--navy);text-decoration:none;cursor:pointer;padding:0}}
.icon-btn:hover{{border-color:var(--teal);color:var(--teal);text-decoration:none}}
.icon-btn svg{{width:18px;height:18px;display:block}}
.pg-top{{display:flex;align-items:center;gap:12px;margin-bottom:18px}}
.pg-back{{flex:none;width:36px;height:36px;border-radius:8px;border:1px solid var(--border);background:var(--surface);color:var(--secondary);
  display:grid;place-items:center;text-decoration:none;cursor:pointer;padding:0}}
.pg-back:hover{{border-color:var(--teal);color:var(--teal);text-decoration:none}}
.pg-back svg{{width:18px;height:18px;display:block}}
.pg-head{{min-width:0;flex:1}}
h1{{font-size:clamp(1.25rem,4vw,1.55rem);letter-spacing:-.03em;line-height:1.2;margin:0;font-weight:800}}
.seo-blurb{{font-size:13.5px;color:var(--secondary);margin:0 0 14px;line-height:1.55}}
.caveat{{font-size:12.5px;color:var(--muted);margin:0 0 16px;line-height:1.45}}
.verdict{{display:flex;gap:12px;align-items:flex-start;padding:14px;border-radius:12px;border:1px solid;margin:0 0 14px}}
.verdict.in{{background:var(--teal-soft);border-color:rgba(15,148,136,.35);color:var(--teal-text)}}
.verdict.out{{background:var(--red-soft);border-color:rgba(220,38,38,.28);color:var(--red-text)}}
.vic{{flex:none;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:var(--surface)}}
.vic svg{{width:20px;height:20px}}
.vbody{{flex:1;min-width:0}}
.vmain{{font-size:1.2rem;font-weight:800;letter-spacing:-.01em;line-height:1.2}}
.vmain .mono{{font-family:var(--mono)}}
.vsub{{font-size:12.5px;color:var(--secondary);margin-top:4px;line-height:1.4}}
.chips{{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}}
.chip{{display:inline-flex;font-family:var(--mono);font-size:11px;font-weight:700;letter-spacing:.03em;
  padding:4px 9px;border-radius:999px;background:var(--teal-soft);color:var(--teal-text)}}
.chip.out{{background:var(--red-soft);color:var(--red-text)}}
.chip.star{{background:var(--amber-soft);color:var(--amber)}}
.dots{{display:flex;width:100%;gap:4px;margin:0 0 14px}}
.dot{{flex:1;min-width:0;height:32px;border-radius:6px;background:var(--border-strong)}}
.dot.on{{background:var(--teal)}}
.stats-line{{display:grid;grid-template-columns:repeat(4,1fr);width:100%;gap:8px;margin:0 0 10px}}
.stat{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;gap:2px;text-align:left}}
.stat .sv{{font-family:var(--mono);font-size:1.35rem;font-weight:800;line-height:1;letter-spacing:-.02em;color:var(--navy)}}
.stat .sv.up{{color:var(--teal-text)}}
.stat .sv.down{{color:var(--red-text)}}
.stat .sl{{font-size:11.5px;color:var(--muted);font-weight:600}}
.actions{{display:flex;justify-content:center;align-items:center;margin:4px 0 16px}}
.btn{{appearance:none;border:1px solid var(--border-strong);background:var(--surface);color:var(--navy);
  font:inherit;font-weight:700;font-size:13.5px;padding:10px 18px;border-radius:8px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}}
.btn:hover{{border-color:var(--teal);color:var(--teal);text-decoration:none}}
.related{{margin:0 0 18px;padding:14px;border:1px solid var(--border);border-radius:12px;background:var(--surface)}}
.related h2{{font-size:13px;margin:0 0 10px;font-weight:800;letter-spacing:-.01em;color:var(--navy)}}
.related .links{{display:flex;flex-wrap:wrap;gap:8px}}
.related a.tk-link{{font-family:var(--mono);font-size:12.5px;font-weight:700;padding:6px 10px;border-radius:8px;
  border:1px solid var(--border);background:var(--off);color:var(--navy);text-decoration:none}}
.related a.tk-link:hover{{border-color:var(--teal);color:var(--teal);text-decoration:none}}
.related a.tk-link.in{{color:var(--teal-text);border-color:rgba(15,148,136,.35)}}
.related a.tk-link.out{{color:var(--red-text);border-color:rgba(220,38,38,.28)}}
.related .more{{display:block;margin:10px 0 0;font-size:12.5px}}
.foot{{margin-top:auto;padding-top:8px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);
  display:flex;flex-wrap:wrap;gap:10px 12px;align-items:center;justify-content:space-between}}
.foot-meta{{display:inline-flex;flex-wrap:wrap;align-items:center;gap:5px 10px}}
.foot-social{{display:inline-flex;gap:6px;margin-left:auto}}
.foot .soc{{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:6px;border:1px solid var(--border);color:var(--muted);background:var(--surface);text-decoration:none}}
.foot .soc:hover{{color:var(--teal);border-color:var(--teal);text-decoration:none}}
.foot .soc svg{{width:14px;height:14px}}
.foot .sep{{opacity:.45}}
@media(max-width:560px){{
  .stats-line{{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}}
  .stat{{padding:10px 10px}}
  .stat .sv{{font-size:1.25rem}}
  .stat .sl{{font-size:11px}}
}}
@media(max-width:380px){{
  .stat{{padding:8px 8px}}
  .stat .sv{{font-size:1.15rem}}
  .stat .sl{{font-size:10.5px}}
}}
@media(prefers-reduced-motion:reduce){{*{{animation-duration:.01ms!important;transition-duration:.01ms!important}}}}
</style>
<link rel="stylesheet" href="/desojk.css?v={CACHE_V}">
</head>
<body>
<div class="wrap">
  <div class="top">
    <a class="brand" href="/">
      <span class="brand-ic" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="10.5" cy="12.5" r="7.2" fill="#2DD4BF"/>
          <circle cx="13.8" cy="10.4" r="6" fill="#0B1F3A"/>
          <path d="M17.4 6.8L17.9 8.1L19.2 8.6L17.9 9.1L17.4 10.4L16.9 9.1L15.6 8.6L16.9 8.1Z" fill="#FBBF24"/>
        </svg>
      </span>
      <span><span class="wm">Daftar Efek Syariah</span><span class="by">by @lotmetrik</span></span>
    </a>
    <div class="nav-act">
      <a class="icon-btn" href="/#panduan" aria-label="Panduan &amp; sumber" title="Panduan">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/></svg>
      </a>
      <button type="button" class="icon-btn" id="themeBtn" aria-label="Ganti tema terang atau terminal" aria-pressed="false" title="Terang / Terminal">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
      </button>
    </div>
  </div>

  <div class="pg-top">
    <a class="pg-back" href="/" aria-label="Kembali ke dashboard" title="Kembali ke dashboard">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>
    </a>
    <div class="pg-head">
      <h1>{h1}</h1>
    </div>
  </div>

  <div class="verdict {verdict_cls}">
    <span class="vic" aria-hidden="true">{vic}</span>
    <div class="vbody">
      <div class="vmain"><span class="mono">{esc(code)}</span> {esc(verdict)}</div>
      <div class="vsub">{status_line}</div>
    </div>
  </div>

  <p class="seo-blurb">{esc(seo_blurb)}</p>
  <p class="caveat">Angka muncul &amp; % syariah dihitung dari seluruh rilis DES sejak {esc(first_lab)}. Kalau emiten baru IPO, cek dulu kapan listing-nya agar tidak salah baca.</p>

{("  " + chips_html) if chips_html else ""}
  <div class="dots" role="img" aria-label="{esc(aria_dots)}">{dots_html}</div>
  <div class="stats-line" aria-label="Ringkasan jejak">
    <div class="stat"><span class="sv">{pct}%</span><span class="sl">rilis syariah</span></div>
    <div class="stat"><span class="sv">{count}/{N}</span><span class="sl">muncul</span></div>
    <div class="stat"><span class="sv up">{enters}</span><span class="sl">masuk</span></div>
    <div class="stat"><span class="sv down">{exits}</span><span class="sl">keluar</span></div>
  </div>

  <div class="actions">
    <button type="button" class="btn" id="shareBtn" data-url="{url}" data-text="{esc(share_text)}">Bagikan</button>
  </div>

  {related_html}

  <div class="foot">
    <div class="foot-meta">
      <span>© {esc(last_y)} <a href="https://lotmetrik.my.id/" rel="noopener" target="_blank">Lotmetrik</a></span>
      <span class="sep">·</span>
      <span>Sumber: <a href="https://ojk.go.id/id/kanal/syariah/data-dan-statistik/daftar-efek-syariah/" rel="noopener" target="_blank">DES OJK</a></span>
    </div>
    <span class="foot-social" aria-label="Sosial Lotmetrik">
      <a class="soc" href="https://instagram.com/lotmetrik" rel="noopener" target="_blank" aria-label="Instagram Lotmetrik" title="Instagram">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>
      </a>
      <a class="soc" href="https://t.me/lotmetrik?direct" rel="noopener" target="_blank" aria-label="DM Telegram @lotmetrik (bantuan)" title="DM @lotmetrik">
        <svg viewBox="0 0 24 24" fill="currentColor"><path d="M21.5 4.3L2.8 11.5c-1.3.5-1.3 1.2-.2 1.5l4.8 1.5 1.8 5.6c.2.7.4.9 1 .9.6 0 .8-.3 1.1-.6l2.7-2.6 5.6 4.1c1 .6 1.8.3 2-.9l3.5-16.5c.4-1.5-.5-2.1-1.6-1.7zM9.3 14.7l-.2 3.3 1.1-2.2 8.7-7.8c.3-.3 0-.4-.4-.2L9.3 14.7z"/></svg>
      </a>
      <a class="soc" href="https://tiktok.com/@lotmetrik" rel="noopener" target="_blank" aria-label="TikTok Lotmetrik" title="TikTok">
        <svg viewBox="0 0 24 24" fill="currentColor"><path d="M19.59 6.69a4.278 4.278 0 0 1-1.62-3.52h-3.18v13.44a2.83 2.83 0 1 1-2.4-2.8V10.2a6.16 6.16 0 0 0-.96-.07 6.06 6.06 0 1 0 5.04 10.36 6.04 6.04 0 0 0 1.12-3.52V8.36a8.13 8.13 0 0 0 4.76 1.53V6.7a4.77 4.77 0 0 1-2.76-.01z"/></svg>
      </a>
      <a class="soc" href="https://x.com/lotmetrik" rel="noopener" target="_blank" aria-label="X Lotmetrik" title="X">
        <svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.6 2.8h3.2l-7 8 8.2 10.4h-6.3l-4.9-6.3-5.6 6.3H2l7.3-8.3L1.4 2.8h6.4l4.6 5.9 5.2-5.9zm-1.1 16.5h1.8L7.3 4.6H5.4l11.1 14.7z"/></svg>
      </a>
      <a class="soc" href="https://www.youtube.com/@lotmetrik" rel="noopener" target="_blank" aria-label="YouTube Lotmetrik" title="YouTube">
        <svg viewBox="0 0 24 24" fill="currentColor"><path d="M22.5 7.2a3 3 0 0 0-2.1-2.1C18.6 4.6 12 4.6 12 4.6s-6.6 0-8.4.5A3 3 0 0 0 1.5 7.2C1 9 1 12 1 12s0 3 .5 4.8a3 3 0 0 0 2.1 2.1c1.8.5 8.4.5 8.4.5s6.6 0 8.4-.5a3 3 0 0 0 2.1-2.1c.5-1.8.5-4.8.5-4.8s0-3-.5-4.8zM9.8 15.4V8.6l5.9 3.4-5.9 3.4z"/></svg>
      </a>
    </span>
  </div>
</div>
<script src="/share.js?v={CACHE_V}" defer></script>
</body>
</html>
"""


def _shell_css() -> str:
    """CSS bersama halaman saham & rilis-terbaru (f-string siap pakai)."""
    return """
:root{--navy:#0B1F3A;--teal:#0F9488;--teal-text:#0D7A70;--teal-soft:rgba(20,184,166,.12);
  --red:#DC2626;--red-text:#B91C1C;--red-soft:rgba(239,68,68,.10);
  --amber:#D97706;--amber-soft:rgba(245,158,11,.14);
  --off:#F5F7FA;--muted:#5F7186;--secondary:#44566B;--border:#D7DEE7;--border-strong:#B9C4D2;--white:#fff;--surface:#fff;
  --mono:'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace;
  --sans:'Plus Jakarta Sans',ui-sans-serif,system-ui,sans-serif}
[data-theme="terminal"]{--off:#0B1F3A;--white:#122A4A;--surface:#122A4A;--navy:#F5F7FA;
  --muted:#B9C4D2;--secondary:#EAEEF3;--border:#284B76;--border-strong:#3A5E8C;
  --teal:#2DD4BF;--teal-text:#5EEAD4;--teal-soft:rgba(45,212,191,.18);
  --red:#FCA5A5;--red-text:#FCA5A5;--red-soft:rgba(248,113,113,.18);
  --amber:#FBBF24;--amber-soft:rgba(251,191,36,.20)}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;font-family:var(--sans);background:var(--off);color:var(--navy);
  -webkit-font-smoothing:antialiased;line-height:1.5}
a{color:var(--teal);font-weight:600;text-decoration:none}
a:hover{text-decoration:underline}
:focus{outline:none}
:focus-visible{outline:2px solid var(--teal-text);outline-offset:3px}
.icon-btn:focus-visible,.pg-back:focus-visible,.btn:focus-visible,.foot .soc:focus-visible{outline:2px solid var(--teal-text);outline-offset:3px}
.wrap{flex:1;display:flex;flex-direction:column;width:100%;max-width:1180px;margin:0 auto;padding:18px 18px 24px;box-sizing:border-box}
.top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:18px}
.brand{display:inline-flex;align-items:center;gap:10px;color:inherit;text-decoration:none;min-width:0}
.brand:hover{text-decoration:none}
.brand-ic{width:36px;height:36px;border-radius:8px;background:#0B1F3A;display:grid;place-items:center;flex:none;border:1px solid var(--border)}
.brand-ic svg{width:22px;height:22px}
.wm{display:block;font-weight:800;font-size:13px;letter-spacing:-.02em;line-height:1.15}
.by{display:block;font-size:11px;font-weight:600;color:var(--muted);letter-spacing:.04em;text-transform:lowercase}
.nav-act{display:flex;align-items:center;gap:8px;flex:none}
.icon-btn{background:var(--surface);border:1px solid var(--border);width:36px;height:36px;border-radius:8px;
  display:grid;place-items:center;color:var(--navy);text-decoration:none;cursor:pointer;padding:0}
.icon-btn:hover{border-color:var(--teal);color:var(--teal);text-decoration:none}
.icon-btn svg{width:18px;height:18px;display:block}
.pg-top{display:flex;align-items:center;gap:12px;margin-bottom:18px}
.pg-back{flex:none;width:36px;height:36px;border-radius:8px;border:1px solid var(--border);background:var(--surface);color:var(--secondary);
  display:grid;place-items:center;text-decoration:none;cursor:pointer;padding:0}
.pg-back:hover{border-color:var(--teal);color:var(--teal);text-decoration:none}
.pg-back svg{width:18px;height:18px;display:block}
.pg-head{min-width:0;flex:1}
h1{font-size:clamp(1.25rem,4vw,1.55rem);letter-spacing:-.03em;line-height:1.2;margin:0;font-weight:800}
.lead{font-size:13.5px;color:var(--secondary);margin:0 0 16px;line-height:1.55}
.caveat{font-size:12.5px;color:var(--muted);margin:0 0 18px;line-height:1.45}
.stats-line{display:grid;grid-template-columns:repeat(3,1fr);width:100%;gap:8px;margin:0 0 18px}
.stat{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;gap:2px;text-align:left}
.stat .sv{font-family:var(--mono);font-size:1.35rem;font-weight:800;line-height:1;letter-spacing:-.02em;color:var(--navy)}
.stat .sv.up{color:var(--teal-text)}
.stat .sv.down{color:var(--red-text)}
.stat .sl{font-size:11.5px;color:var(--muted);font-weight:600}
.io-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:0 0 18px}
.io-col{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:14px;min-width:0}
.io-col h2{font-size:13px;font-weight:800;margin:0 0 10px;display:flex;align-items:center;gap:8px}
.io-col.in h2{color:var(--teal-text)}
.io-col.out h2{color:var(--red-text)}
.io-col h2 .c{font-family:var(--mono);font-weight:700;color:var(--muted)}
.io-links{display:flex;flex-wrap:wrap;gap:8px}
.io-links a{font-family:var(--mono);font-size:12.5px;font-weight:700;padding:6px 10px;border-radius:8px;
  border:1px solid var(--border);background:var(--off);text-decoration:none}
.io-col.in .io-links a{color:var(--teal-text);border-color:rgba(15,148,136,.35)}
.io-col.out .io-links a{color:var(--red-text);border-color:rgba(220,38,38,.28)}
.io-links a:hover{border-color:var(--teal);color:var(--teal);text-decoration:none}
.io-empty{font-size:13px;color:var(--muted);margin:0}
.foot{margin-top:auto;padding-top:8px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);
  display:flex;flex-wrap:wrap;gap:10px 12px;align-items:center;justify-content:space-between}
.foot-meta{display:inline-flex;flex-wrap:wrap;align-items:center;gap:5px 10px}
.foot-social{display:inline-flex;gap:6px;margin-left:auto}
.foot .soc{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:6px;border:1px solid var(--border);color:var(--muted);background:var(--surface);text-decoration:none}
.foot .soc:hover{color:var(--teal);border-color:var(--teal);text-decoration:none}
.foot .soc svg{width:14px;height:14px}
.foot .sep{opacity:.45}
@media(max-width:720px){.io-grid{grid-template-columns:1fr}}
@media(max-width:560px){.stats-line{grid-template-columns:1fr;gap:8px}}
@media(prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;transition-duration:.01ms!important}}
""".strip()


def rilis_terbaru_html(
    meta: list,
    names: dict,
    entered: list[str],
    exited: list[str],
    present: dict[str, str],
) -> str:
    last = meta[-1]
    last_lab = public_label(last)
    last_y = last["date"].split()[-1]
    kep = last.get("kep") or last.get("KEP") or ""
    # hitung total kini dari bitstring
    total_now = sum(1 for b in present.values() if b and b[-1] == "1")
    url = f"{SITE}/rilis-terbaru"
    title = "Saham masuk & keluar Daftar Efek Syariah (rilis terbaru) · Lotmetrik"
    desc = (
        f"Rilis Daftar Efek Syariah OJK {last_lab}: "
        f"{len(entered)} saham masuk, {len(exited)} saham keluar. "
        f"Total kini {total_now} efek. Data resmi OJK, edukasi Lotmetrik."
    )
    lead = (
        f"Ringkasan pergerakan Daftar Efek Syariah OJK pada rilis {last_lab}"
        + (f" ({kep})" if kep else "")
        + f". Ada {len(entered)} saham masuk dan {len(exited)} saham keluar. "
        f"Total efek syariah di rilis ini: {total_now}."
    )

    def links(codes: list[str], cls: str) -> str:
        if not codes:
            return '<p class="io-empty">Tidak ada.</p>'
        return (
            '<div class="io-links">'
            + "".join(
                f'<a href="/saham/{c.lower()}" title="{esc(names.get(c) or c)}">{esc(c)}</a>'
                for c in codes
            )
            + "</div>"
        )

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": title,
                "url": url,
                "description": desc,
                "inLanguage": "id-ID",
                "isPartOf": {"@type": "WebSite", "name": "Daftar Efek Syariah", "url": SITE + "/"},
                "dateModified": iso_date(last["date"]),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Daftar Efek Syariah", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "Rilis terbaru", "item": url},
                ],
            },
        ],
    }

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script src="/analytics.js" defer></script>
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0B1F3A">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Lotmetrik">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=JetBrains+Mono:wght@600;700&display=swap">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{_shell_css()}
</style>
<link rel="stylesheet" href="/desojk.css?v={CACHE_V}">
</head>
<body>
<div class="wrap">
  <div class="top">
    <a class="brand" href="/">
      <span class="brand-ic" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="10.5" cy="12.5" r="7.2" fill="#2DD4BF"/>
          <circle cx="13.8" cy="10.4" r="6" fill="#0B1F3A"/>
          <path d="M17.4 6.8L17.9 8.1L19.2 8.6L17.9 9.1L17.4 10.4L16.9 9.1L15.6 8.6L16.9 8.1Z" fill="#FBBF24"/>
        </svg>
      </span>
      <span><span class="wm">Daftar Efek Syariah</span><span class="by">by @lotmetrik</span></span>
    </a>
    <div class="nav-act">
      <a class="icon-btn" href="/#panduan" aria-label="Panduan &amp; sumber" title="Panduan">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/></svg>
      </a>
      <button type="button" class="icon-btn" id="themeBtn" aria-label="Ganti tema terang atau terminal" aria-pressed="false" title="Terang / Terminal">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
      </button>
    </div>
  </div>

  <div class="pg-top">
    <a class="pg-back" href="/" aria-label="Kembali ke dashboard" title="Kembali ke dashboard">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>
    </a>
    <div class="pg-head">
      <h1>Saham yang masuk &amp; keluar Daftar Efek Syariah di rilis terbaru</h1>
    </div>
  </div>

  <p class="lead">{esc(lead)}</p>
  <p class="caveat">Keluar dari Daftar Efek Syariah bukan berarti delisting dari bursa. Status bisa berubah lagi di rilis berikutnya. Edukasi berbasis data, bukan rekomendasi beli/jual.</p>

  <div class="stats-line" aria-label="Ringkasan rilis terbaru">
    <div class="stat"><span class="sv">{total_now}</span><span class="sl">efek di rilis ini</span></div>
    <div class="stat"><span class="sv up">{len(entered)}</span><span class="sl">saham masuk</span></div>
    <div class="stat"><span class="sv down">{len(exited)}</span><span class="sl">saham keluar</span></div>
  </div>

  <div class="io-grid">
    <section class="io-col out" aria-label="Saham keluar">
      <h2>Keluar <span class="c">{len(exited)}</span></h2>
      {links(exited, "out")}
    </section>
    <section class="io-col in" aria-label="Saham masuk">
      <h2>Masuk <span class="c">{len(entered)}</span></h2>
      {links(entered, "in")}
    </section>
  </div>

  <div class="foot">
    <div class="foot-meta">
      <span>© {esc(last_y)} <a href="https://lotmetrik.my.id/" rel="noopener" target="_blank">Lotmetrik</a></span>
      <span class="sep">·</span>
      <span>Sumber: <a href="https://ojk.go.id/id/kanal/syariah/data-dan-statistik/daftar-efek-syariah/" rel="noopener" target="_blank">DES OJK</a></span>
    </div>
    <span class="foot-social" aria-label="Sosial Lotmetrik">
      <a class="soc" href="https://instagram.com/lotmetrik" rel="noopener" target="_blank" aria-label="Instagram Lotmetrik" title="Instagram">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>
      </a>
      <a class="soc" href="https://t.me/lotmetrik?direct" rel="noopener" target="_blank" aria-label="DM Telegram @lotmetrik (bantuan)" title="DM @lotmetrik">
        <svg viewBox="0 0 24 24" fill="currentColor"><path d="M21.5 4.3L2.8 11.5c-1.3.5-1.3 1.2-.2 1.5l4.8 1.5 1.8 5.6c.2.7.4.9 1 .9.6 0 .8-.3 1.1-.6l2.7-2.6 5.6 4.1c1 .6 1.8.3 2-.9l3.5-16.5c.4-1.5-.5-2.1-1.6-1.7zM9.3 14.7l-.2 3.3 1.1-2.2 8.7-7.8c.3-.3 0-.4-.4-.2L9.3 14.7z"/></svg>
      </a>
      <a class="soc" href="https://tiktok.com/@lotmetrik" rel="noopener" target="_blank" aria-label="TikTok Lotmetrik" title="TikTok">
        <svg viewBox="0 0 24 24" fill="currentColor"><path d="M19.59 6.69a4.278 4.278 0 0 1-1.62-3.52h-3.18v13.44a2.83 2.83 0 1 1-2.4-2.8V10.2a6.16 6.16 0 0 0-.96-.07 6.06 6.06 0 1 0 5.04 10.36 6.04 6.04 0 0 0 1.12-3.52V8.36a8.13 8.13 0 0 0 4.76 1.53V6.7a4.77 4.77 0 0 1-2.76-.01z"/></svg>
      </a>
    </span>
  </div>
</div>
<script src="/share.js?v={CACHE_V}" defer></script>
</body>
</html>
"""


def write_sitemap(
    codes: list[str],
    release_records: list[dict],
    lastmod: str = "",
) -> None:
    lm = f"\n    <lastmod>{lastmod}</lastmod>" if lastmod else ""
    urls = [
        f"  <url>\n    <loc>{SITE}/</loc>{lm}\n    <changefreq>monthly</changefreq>\n    <priority>1.0</priority>\n  </url>",
        f"  <url>\n    <loc>{SITE}/saham/</loc>{lm}\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>",
        f"  <url>\n    <loc>{SITE}/rilis/</loc>{lm}\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>",
    ]
    for record in release_records:
        release_lastmod = iso_date(record["meta"]["date"])
        release_lm = (
            f"\n    <lastmod>{release_lastmod}</lastmod>"
            if release_lastmod
            else ""
        )
        urls.append(
            f"  <url>\n    <loc>{SITE}{record['url']}</loc>{release_lm}\n"
            f"    <changefreq>yearly</changefreq>\n    <priority>0.8</priority>\n  </url>"
        )
    for c in codes:
        urls.append(
            f"  <url>\n    <loc>{SITE}/saham/{c.lower()}</loc>{lm}\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>"
        )
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    open(SITEMAP, "w", encoding="utf-8", newline="\n").write(body)


def main() -> None:
    from saham_index import build_saham_index
    from release_pages import (
        cache_version_from_index,
        generate_release_pages,
        public_label,
        release_url,
        write_redirects,
    )

    des = load_des()
    meta = des["meta"]
    names = des.get("names") or {}
    present = des["present"]
    codes = sorted(present.keys())
    if not codes:
        die("data.js tidak punya saham.")

    entered, exited = compute_deltas(present)
    total_now = sum(1 for b in present.values() if b and b[-1] == "1")
    cache_version = cache_version_from_index(ROOT, CACHE_V)
    latest_release_url = release_url(meta[-1])

    os.makedirs(SAHAM_DIR, exist_ok=True)
    for old in os.listdir(SAHAM_DIR):
        if old.lower().endswith(".html"):
            try:
                os.remove(os.path.join(SAHAM_DIR, old))
            except OSError as e:
                print(f"[WARN] gagal hapus {old}: {e}")

    for code in codes:
        bits = present[code]
        if len(bits) != len(meta):
            die(f"Panjang bitstring {code} ({len(bits)}) != jumlah rilis ({len(meta)})")
        name = names.get(code) or code
        related = related_block_html(
            code,
            bits,
            present,
            names,
            entered,
            exited,
            latest_release_url,
        )
        html = page_html(code, name, bits, meta, related)
        path = os.path.join(SAHAM_DIR, f"{code.lower()}.html")
        open(path, "w", encoding="utf-8", newline="\n").write(html)

    lastmod = iso_date(meta[-1]["date"]) if meta else ""
    last_lab = public_label(meta[-1])
    last_y = meta[-1]["date"].split()[-1]
    open(os.path.join(SAHAM_DIR, "index.html"), "w", encoding="utf-8", newline="\n").write(
        build_saham_index(
            last_lab=last_lab,
            last_y=last_y,
            lastmod=lastmod,
            entered=entered,
            exited=exited,
            total_now=total_now,
            total_history=len(present),
            cache_version=cache_version,
            latest_release_url=latest_release_url,
        )
    )

    release_records = generate_release_pages(
        ROOT, meta, present, names, cache_version
    )
    write_redirects(ROOT, meta)
    legacy_latest = os.path.join(ROOT, "rilis-terbaru.html")
    if os.path.exists(legacy_latest):
        os.remove(legacy_latest)

    write_sitemap(codes, release_records, lastmod)
    print(
        f"[OK] {len(codes)} halaman saham + {len(release_records)} halaman rilis "
        f"+ 2 hub + sitemap.xml ({len(codes) + len(release_records) + 3} URL, "
        f"lastmod {lastmod}, masuk={len(entered)} keluar={len(exited)})"
    )


if __name__ == "__main__":
    main()
