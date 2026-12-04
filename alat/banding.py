#!/usr/bin/env python3
"""banding.py <folder_episode> [id_bab ...]
Bandingkan naskah.md (kolom VO tabel di bawah heading "## Bab <id>") dengan transkrip rekaman.
Keluaran: rasio kemiripan + daftar beda per bab, lalu semua kalimat rekaman yang memuat angka (WAJIB dicek manual ke naskah:
transkrip menulis angka dengan digit, naskah dengan huruf, jadi angka tidak ikut dibandingkan otomatis).
Rasio < 0,90 atau beda yang mengubah arti -> laporkan ke pemilik sebelum produksi (rekam ulang, atau benarkan di layar + SRT)."""
import json, re, sys, os, difflib
if len(sys.argv) < 2: sys.exit(__doc__)
EP = os.path.abspath(sys.argv[1]); cfg = json.load(open(os.path.join(EP, "episode.json"), encoding="utf-8"))
NUM = set("nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas belas puluh ratus ribu juta seratus seribu sejuta koma persen setengah".split())
def norm(t): return [x for x in re.findall(r"[a-z0-9]+", t.lower().replace("-", " ")) if not re.search(r"\d", x) and x not in NUM]
nas = open(os.path.join(EP, "01-brief-riset", "naskah.md"), encoding="utf-8").read()
for b in cfg["bab"]:
    k = b["id"]
    if sys.argv[2:] and k not in sys.argv[2:]: continue
    m = re.search(r"^## Bab %s\b.*?(?=^## |\Z)" % re.escape(k), nas, re.S | re.M | re.I)
    tp = os.path.join(EP, "02-audio", "transkrip", f"vo-{k}.json")
    if not m or not os.path.exists(tp): print(f"== {k}: naskah/transkrip tidak ketemu"); continue
    kol = [r.split("|") for r in m.group(0).splitlines() if r.startswith("| ") and r.count("|") > 4 and not r.startswith("| #") and not r.startswith("| ---")]
    vo = " ".join(c[3] for c in kol); sg = json.load(open(tp, encoding="utf-8")); tr = " ".join(s["teks"] for s in sg)
    x, y = norm(vo), norm(tr); sm = difflib.SequenceMatcher(None, x, y, autojunk=False)
    print(f"== Bab {k}: rasio {sm.ratio():.3f}")
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal": print(f"  {op}: naskah[{' '.join(x[max(0, i1 - 2):i2 + 2])}] -> VO[{' '.join(y[max(0, j1 - 2):j2 + 2])}]")
    for i, s in enumerate(sg):
        if re.search(r"\d", s["teks"]): print(f"  angka #{i} @{s['t0']:.1f}s: {s['teks']}")
