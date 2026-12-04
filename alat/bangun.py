#!/usr/bin/env python3
"""bangun.py <folder_episode> <id_bab>
Merakit satu bab jadi proyek Motion Format di <ep>/05-adegan/bab<id>/ dari 04-mesin/ (mesin dasar + modul episode),
alat/mesin/gaya-v3/*.js, dan 05-adegan/bab/bab<id>.js. Lihat panduan/09-mesin-dan-perintah.md."""
import sys, os, shutil, json
if len(sys.argv) != 3: sys.exit(__doc__)
EP = os.path.abspath(sys.argv[1]); N = sys.argv[2]; KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mesin")
def cari(nama):
    for d in (os.path.join(EP, "04-mesin"), KIT):
        p = os.path.join(d, nama)
        if os.path.exists(p): return p
    sys.exit("tidak ketemu: " + nama)
bab = os.path.join(EP, "05-adegan", "bab", f"bab{N}.js")
if not os.path.exists(bab): sys.exit("belum ada: " + bab)
BAKU = ["mesin-peta.html", "mesin2.js", "penampang.js"]
bagian = [cari(x) for x in BAKU]
md = os.path.join(EP, "04-mesin"); cfgp = os.path.join(EP, "episode.json")
GAYA = json.load(open(cfgp, encoding="utf-8")).get("gaya") if os.path.exists(cfgp) else None
V2 = GAYA in ("v3",)   # v2 bawaan Ep 6 awal; v3 bawaan sejak Ep 6 rev (templat/episode.json)
if V2 and any(not p.startswith(md) for p in bagian):
    sys.exit("gaya v2 butuh mesin dasar 2D di <ep>/mesin/: salin alat/mesin/dasar/* ke 04-mesin lalu sesuaikan wilayah (panduan/09)")
modul = {f: os.path.join(md, f) for f in (os.listdir(md) if os.path.isdir(md) else []) if f.endswith(".js") and f not in BAKU and f != "daratan-50m.js"}
if V2:   # modul v2 kit (ui, vox, paralaks, ilustrasi, adegan-a) ikut otomatis; salinan episode dengan nama sama menang
    gv = os.path.join(KIT, "gaya-v3"); modul = {**{f: os.path.join(gv, f) for f in os.listdir(gv) if f.endswith(".js")}, **modul}
bagian += [modul[f] for f in sorted(modul)]
bagian.append(bab)
html = "".join(open(p, encoding="utf-8").read() + "\n" for p in bagian)
out = os.path.join(EP, "05-adegan", f"bab{N}"); os.makedirs(os.path.join(out, "assets", "gambar"), exist_ok=True)
shutil.copy(cari("daratan-50m.js"), out)
g = os.path.join(EP, "03-aset", "gambar")
if os.path.isdir(g):
    for f in os.listdir(g):
        if os.path.isfile(os.path.join(g, f)): shutil.copy(os.path.join(g, f), os.path.join(out, "assets", "gambar"))
cfg = os.path.join(EP, "episode.json")
if os.path.exists(cfg):
    for d in json.load(open(cfg, encoding="utf-8")).get("aset_bab", {}).get(N, []):
        shutil.copytree(os.path.join(EP, "03-aset", d), os.path.join(out, "assets", d), dirs_exist_ok=True)
if not os.path.exists(os.path.join(out, "waktu.js")):
    open(os.path.join(out, "waktu.js"), "w").write("window.DUR=30;window.SEG=[];window.KATA=[];")
    print("! waktu.js belum ada (audio bab belum dibuat) -> dibuat kosong, DUR=30")
open(os.path.join(out, "scene.html"), "w", encoding="utf-8").write(html)
print("->", os.path.join(out, "scene.html"), len(html), "byte dari", [os.path.basename(p) for p in bagian])
