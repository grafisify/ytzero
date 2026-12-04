#!/usr/bin/env python3
"""final.py <folder_episode> [--frame N0,N1,...]
Teks pendamping unggahan dari waktu.js tiap bab:
  <ep>/06-final/<slug>.id.srt        subtitle (dirapikan: episode.json "ganti" + "baris")
  <ep>/final/chapter.txt          chapter YouTube (awal tiap bab)
  <ep>/final/deskripsi-youtube.md dari <ep>/deskripsi.tmpl.md, {{CHAPTER}} diganti
Durasi bab = jumlah frame video / fps bila <ep>/final/frame.json ada (ditulis render_lokal.py) atau --frame diberikan; kalau belum, dari DUR (perkiraan).
JALANKAN ULANG setelah render selesai supaya SRT dan chapter pas dengan video.
episode.json:
  "ganti": [["\\\\bmegat(ras|rust)\\\\b", "megathrust"], ...]   regex -> pengganti, untuk salah dengar yang berulang (huruf besar di awal baris dijaga)
  "baris": {"3#18": "Sekitar 250 km garis pantai terdampak."}   ganti satu segmen penuh (bab#indeks; indeks = nomor yang dicetak audio_lib)"""
import re, json, sys, os
if len(sys.argv) < 2: sys.exit(__doc__)
EP = os.path.abspath(sys.argv[1]); cfg = json.load(open(os.path.join(EP, "episode.json"), encoding="utf-8")); FPS = cfg.get("fps", 30)
GANTI = cfg.get("ganti", []); BARIS = cfg.get("baris", {}); F = os.path.join(EP, "06-final"); os.makedirs(F, exist_ok=True)
frames = None
if "--frame" in sys.argv: frames = {b["id"]: int(x) for b, x in zip(cfg["bab"], sys.argv[sys.argv.index("--frame") + 1].split(","))}
elif os.path.exists(os.path.join(F, "frame.json")): frames = json.load(open(os.path.join(F, "frame.json")))
def seg(i):
    s = open(os.path.join(EP, "05-adegan", f"bab{i}", "waktu.js"), encoding="utf-8").read()
    return float(re.search(r"window.DUR=([0-9.]+)", s).group(1)), json.loads(re.search(r"window.SEG=(\[.*?\]);", s, re.S).group(1))
def rapi(k, t):
    t = BARIS.get(k, t)
    for a, b in GANTI:
        def f(m, b=b):
            r = m.expand(b); return r[:1].upper() + r[1:] if m.start() == 0 and m.group(0)[:1].isupper() else r
        t = re.sub(a, f, t)
    return t
def belah(a, b, t, maks=84):   # cue panjang dibelah di tanda baca terdekat tengah
    if len(t) <= maks: return [(a, b, t)]
    ks = [m.end() for m in re.finditer(r"[,.:;?!] ", t)] or [m.end() for m in re.finditer(r" ", t)]
    if not ks: return [(a, b, t)]
    k = min(ks, key=lambda x: abs(x - len(t) / 2)); m = a + (b - a) * k / len(t)
    return belah(a, m - .04, t[:k].strip(), maks) + belah(m + .04, b, t[k:].strip(), maks)
def dua(t, maks=42):           # maks 2 baris x 42 karakter
    if len(t) <= maks: return t
    ks = [m.start() for m in re.finditer(r" ", t)]
    if not ks: return t
    k = min(ks, key=lambda x: abs(x - len(t) / 2)); return t[:k] + "\n" + t[k + 1:]
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"
off = 0.0; cues = []; ch = []
for b in cfg["bab"]:
    dur, sg = seg(b["id"]); dv = frames[b["id"]] / FPS if frames and b["id"] in frames else dur
    if b.get("judul"): ch.append((off, b["judul"]))
    for i, x in enumerate(sg):
        for a, e, t in belah(x["a"], x["b"], rapi(f"{b['id']}#{i}", x["teks"])): cues.append((off + a, off + e, t))
    off += dv
for i in range(len(cues) - 1):   # tanpa tumpang tindih; minimal 1 dtk bila ada ruang
    a, e, t = cues[i]; cues[i] = (a, min(max(e, a + 1.0), cues[i + 1][0] - .05), t)
slug = cfg.get("slug", "episode")
open(os.path.join(F, slug + ".id.srt"), "w", encoding="utf-8").write("".join(f"{i + 1}\n{ts(a)} --> {ts(e)}\n{dua(t)}\n\n" for i, (a, e, t) in enumerate(cues)))
cap = "\n".join(f"{int(o // 60)}:{int(o % 60):02d} {j}" for o, j in ch)
open(os.path.join(F, "chapter.txt"), "w", encoding="utf-8").write(cap + "\n")
tp = os.path.join(EP, "01-brief-riset", "deskripsi.tmpl.md")
if os.path.exists(tp):
    des = open(tp, encoding="utf-8").read().replace("{{CHAPTER}}", cap).replace("{{JUDUL}}", cfg.get("judul", ""))
    open(os.path.join(F, "deskripsi-youtube.md"), "w", encoding="utf-8").write(des)
    sisa = re.findall(r"\{\{[A-Z_]+\}\}|\[ISI[^\]]*\]", des)
    if sisa: print(f"! deskripsi masih punya {len(sisa)} isian kosong ([ISI …]): lengkapi {tp} lalu jalankan ulang")
else: print("! deskripsi.tmpl.md belum ada (salin dari templat/deskripsi-youtube.tmpl.md)")
print(f"total {off:.2f} dtk = {int(off // 60)}:{off % 60:05.2f} · {len(cues)} cue · durasi dari {'frame video' if frames else 'DUR (PERKIRAAN, jalankan ulang setelah render)'}\n{cap}")
# aturan chapter YouTube: mulai 0:00, minimal 3 chapter, tiap chapter >= 10 dtk
if ch:
    jr = [b - a for (a, _), (b, _) in zip(ch, ch[1:] + [(off, "")])]
    if ch[0][0] != 0 or len(ch) < 3 or min(jr) < 10: print("! chapter tidak memenuhi aturan YouTube (0:00 di awal, >= 3 chapter, tiap chapter >= 10 dtk)")
pj = [c for c in cues if len(c[2]) > 84]
if pj: print("! cue terlalu panjang:", len(pj))
