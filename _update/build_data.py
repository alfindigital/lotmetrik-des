# -*- coding: utf-8 -*-
"""
build_data.py — Regenerasi data.js dari Excel OJK + samakan angka statis di index.html.

Baca SEMUA file di _update/ojk_excel/ (nama wajib: DES_<TAHUN>_P<1|2>_KEP<NO>.xlsx),
hitung ulang seluruh matriks kehadiran saham, tulis ../data.js, lalu perbarui angka
statis di ../index.html (deskripsi share, jumlah rilis, rentang tahun) dan naikkan
cache-buster (?v=NNN). Rilis lama memakai tanggal & nomor SK dari data.js yang ada;
rilis BARU mengambil nomor SK lengkap dari header Excel + pola P1=Jun / P2=Des.

Jalankan:  python _update/build_data.py
Butuh:     pip install openpyxl
"""
import os, re, sys, json, glob

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXCEL_DIR = os.path.join(HERE, "ojk_excel")
DATA_JS = os.path.join(ROOT, "data.js")
INDEX = os.path.join(ROOT, "index.html")
sys.path.insert(0, HERE)
from parse_des import des_map, key_of   # parser OJK-excel yang sudah teruji

BLN = {"1": "Jun", "2": "Des"}   # tanggal efektif default: P1 pertengahan tahun, P2 akhir tahun
# Total yang diumumkan resmi oleh OJK untuk rilis yang telah diverifikasi.
EXPECTED_TOTALS = {"2026_P2": 639}


def die(msg):
    print("\n[GAGAL] " + msg)
    sys.exit(1)


def kep_from_workbook(path, key):
    filename = os.path.basename(path)
    tag = re.fullmatch(r'DES_(\d{4})_P[12]_KEP(\d+)\.xlsx', filename)
    if not tag or tag[1] != key[:4]:
        raise ValueError(f"Nama file tidak sesuai periode {key}: {filename}")
    kep_numbers = set()
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        for sheet in workbook:
            for row in sheet.iter_rows(max_row=24, values_only=True):
                cells = [value for value in row if isinstance(value, str)]
                if any("kode saham" in cell.lower() for cell in cells):
                    break
                for cell in cells:
                    kep_numbers.update(re.findall(r'\bKEP-\d+/[A-Z0-9.]+/\d{4}\b', cell.upper()))
    finally:
        workbook.close()
    if len(kep_numbers) != 1:
        raise ValueError(f"{filename}: perlu tepat satu nomor KEP lengkap di header Excel.")
    kep = kep_numbers.pop()
    if not kep.startswith(f"KEP-{tag[2]}/") or not kep.endswith(f"/{tag[1]}"):
        raise ValueError(f"{filename}: nomor keputusan {kep} bertentangan dengan nama berkas.")
    return kep


def load_existing_meta():
    """key -> {date, kep} dari data.js lama, supaya rilis lama tetap persis akurat."""
    if not os.path.exists(DATA_JS):
        return {}
    raw = open(DATA_JS, encoding="utf-8").read()
    try:
        raw = raw[raw.index("{"): raw.rindex("}") + 1]
        d = json.loads(raw)
        return {m["key"]: {"date": m.get("date"), "kep": m.get("kep")} for m in d["meta"]}
    except Exception:
        die("data.js tidak bisa dibaca. Pulihkan metadata lama sebelum membangun ulang.")


def main():
    files = sorted(glob.glob(os.path.join(EXCEL_DIR, "*.xlsx")), key=key_of)
    if not files:
        die(f"Tidak ada file .xlsx di {EXCEL_DIR}\n       Taruh file OJK di sana dulu (nama: DES_2026_P2_KEP60.xlsx).")

    existing = load_existing_meta()
    maps, kepf = {}, {}
    for f in files:
        k = key_of(f)
        if not re.match(r'^\d{4}_P[12]$', k):
            die(f"Nama file salah: {os.path.basename(f)}\n       Harus: DES_<TAHUN>_P<1atau2>_KEP<NOMOR>.xlsx (mis. DES_2026_P2_KEP60.xlsx)")
        if k in maps:
            die(f"Ada lebih dari satu berkas untuk {k}.")
        maps[k] = des_map(f)
        expected_total = EXPECTED_TOTALS.get(k)
        if expected_total is not None and len(maps[k]) != expected_total:
            die(f"{k}: terbaca {len(maps[k])} saham, OJK mengumumkan {expected_total}.")
        if not existing.get(k, {}).get("kep") or k in EXPECTED_TOTALS:
            try:
                kepf[k] = kep_from_workbook(f, k)
            except ValueError as exc:
                die(str(exc))
        if not maps[k]:
            die(f"File {os.path.basename(f)} tidak menghasilkan satu pun kode saham 4-huruf.\n       Kemungkinan format Excel OJK berubah — perlu penyesuaian parser.")

    order = sorted(maps, key=lambda k: (int(k[:4]), k[-1]))

    # ---- validasi rekonsiliasi (prev + masuk - keluar == cur) : WAJIB lolos ----
    ok = True
    print("rilis      total   masuk/keluar")
    for i, k in enumerate(order):
        cur = set(maps[k])
        if i == 0:
            print(f"{k:10s}{len(cur):>6d}   (baseline)")
            continue
        prev = set(maps[order[i - 1]])
        mk, kl = cur - prev, prev - cur
        good = (len(prev) + len(mk) - len(kl) == len(cur))
        ok = ok and good
        print(f"{k:10s}{len(cur):>6d}   +{len(mk)}/-{len(kl)}  {'OK' if good else '!! TIDAK COCOK'}")
    if not ok:
        die("Rekonsiliasi masuk/keluar tidak cocok. Cek file Excel (mungkin salah/ganda/format berubah). Tidak menulis apa pun.")

    names = {}
    for k in order:
        for c, nm in maps[k].items():
            if nm:
                names[c] = nm
    union = sorted(set().union(*[set(maps[k]) for k in order]))
    present = {c: "".join("1" if c in maps[k] else "0" for k in order) for c in union}

    if existing and set(existing) - set(order):
        die(f"Rilis yang terbaca ({len(order)}) LEBIH SEDIKIT dari data sebelumnya ({len(existing)}).\n"
            f"       JANGAN hapus file Excel lama dari _update/ojk_excel/ — semua rilis historis harus tetap ada. Tidak menulis apa pun.")
    meta = []
    for k in order:
        total = len(maps[k])
        previous = existing.get(k, {})
        date = previous.get("date") or f"1 {BLN[k[-1]]} {k[:4]}"
        kep = kepf.get(k) or previous["kep"]
        if not previous:
            print(f"  + RILIS BARU {k}: date='{date}', kep='{kep}'")
            print(f"    (kalau tanggal efektif di SK OJK beda, edit field 'date' rilis ini di data.js lalu jalankan lagi)")
        meta.append({"key": k, "date": date, "kep": kep, "total": total})

    # ---- tulis data.js ----
    header = ("/* Lotmetrik · DES Dashboard data · sumber resmi OJK (Daftar Efek Syariah) "
              + order[0][:4] + "-" + order[-1][:4] + " · desojk.web.id */\n")
    body = "window.DES=" + json.dumps({"meta": meta, "names": names, "present": present}, ensure_ascii=False) + ";\n"
    open(DATA_JS, "w", encoding="utf-8", newline="\n").write(header + body)

    first, last = meta[0]["total"], meta[-1]["total"]
    peak = max(m["total"] for m in meta)
    N = len(meta)
    yEnd = order[-1][:4]

    # ---- samakan angka statis di index.html (yang tak bisa di-update JS) ----
    html = open(INDEX, encoding="utf-8").read()
    before = html
    subs = [
        (r'\d+ jadi \d+ lalu \d+', f'{first} jadi {peak} lalu {last}'),          # og:description
        (r'dari \d+ ke puncak \d+ lalu \d+', f'dari {first} ke puncak {peak} lalu {last}'),  # og:image:alt
        (r'Riwayat \d+ rilis', f'Riwayat {N} rilis'),                             # JSON-LD
        (r'2016([–\-/])20\d\d', r'2016-' + yEnd),                        # rentang tahun → hyphen
    ]
    for pat, rep in subs:
        html = re.sub(pat, rep, html)
    # naikkan cache-buster data.js & app.js
    vs = [int(v) for v in re.findall(r'\.js\?v=(\d+)', html)]
    newv = (max(vs) + 1) if vs else 1
    html = re.sub(r'(\.(?:js|css))\?v=\d+', r'\g<1>?v=' + str(newv), html)
    open(INDEX, "w", encoding="utf-8", newline="\n").write(html)

    print(f"\n[OK] data.js ditulis: {N} rilis · {len(union)} saham unik.")
    print(f"     Kini={last}  Puncak={peak}  Awal={first}  · index.html cache ?v={newv}")

    # ---- halaman SEO per saham + sitemap ----
    from generate_saham import main as gen_saham
    gen_saham()

    print("     og.png belum digambar ulang — jalankan: python _update/render_og.py")


if __name__ == "__main__":
    main()
