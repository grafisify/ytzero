#!/usr/bin/env python3
"""cek_tk.py <folder_episode>
Daftar semua TK('awalan'[, n]) di bab/bab<id>.js tiap bab (dibaca dari episode.json), kata transkrip yang kena,
waktunya, dan segmen tempat kata itu berada.
Dipakai sebelum render untuk menangkap pemicu yang kena kata salah (mis. TK('4') kena "437")."""
import json, os, re, sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
EP = os.path.abspath(sys.argv[1])
cfg = json.load(open(os.path.join(EP, "episode.json"), encoding="utf-8"))
cek_count = 0
for b in cfg["bab"]:
    i = b["id"]
    wp = os.path.join(EP, "05-adegan", f"bab{i}", "waktu.js")
    jp = os.path.join(EP, "05-adegan", "bab", f"bab{i}.js")
    if not (os.path.exists(wp) and os.path.exists(jp)):
        print(f"bab{i}: dilewati (waktu.js atau bab{i}.js belum ada)")
        continue
    w = open(wp, encoding="utf-8").read()
    SEG = json.loads(re.search(r"window.SEG=(\[.*?\]);", w, re.S).group(1))
    KATA = json.loads(re.search(r"window.KATA=(\[.*?\]);", w, re.S).group(1))
    js = open(jp, encoding="utf-8").read()
    for m in sorted(set(re.findall(r"TK\('([^']+)'(?:,\s*(\d+))?\)", js))):
        aw, n = m[0], int(m[1] or 0)
        kena = [k for k in KATA if re.sub(r"[^a-z0-9]", "", k["w"].lower()).startswith(aw)]
        if len(kena) <= n:
            print(f"bab{i} TK('{aw}',{n}) -> TIDAK KETEMU")
            cek_count += 1
            continue
        k = kena[n]
        s = max((j for j, sg in enumerate(SEG) if sg["a"] <= k["t0"] + 0.01), default=-1)
        exact = re.sub(r"[^a-z0-9]", "", k["w"].lower()) == aw
        tanda = "" if exact else "  <-- cek"
        if tanda:
            cek_count += 1
        print(f"bab{i} TK('{aw}',{n}) -> \"{k['w']}\" @{k['t0']:.1f} seg {s}{tanda}")
print(f"selesai · perlu dicek: {cek_count}")
