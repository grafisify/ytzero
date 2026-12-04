#!/usr/bin/env python3
"""capcut_paket.py <folder_episode>  — rakit paket CapCut ke <ep>/08-capcut/ dari hasil render.

Struktur episode: lihat panduan/07-produksi-konten.md §1 (folder bernomor).
Yang dibutuhkan:
  episode.json                {"fps": 30, "slug": "...", "bab": [{"id": "0", "judul": "...", "vo": "vo-00.mp3"}, ...]}
  05-adegan/bab<id>/bab<id>-video.mp4      video bisu per bab
  05-adegan/bab<id>/audio/bab<id>-vo.wav   stem narasi per bab (sudah berjeda sesuai timeline)
  05-adegan/bab<id>/audio/bab<id>-sfx.wav  stem efek per bab (sudah di-duck)
  06-final/frame.json       {"0": <jumlah frame>, ...} — durasi bab = frame / fps
  06-final/<slug>.id.srt
  08-capcut/tambahan.json   opsional: overlay PNG dan teks editable, digabung ke manifes

Keluaran (tidak merender ulang apa pun):
  08-capcut/video-dasar/bab<id>.mp4   hardlink bila bisa (hemat disk), kalau tidak: salin
  08-capcut/audio/vo-gabung.wav       semua bab berurutan, 48 kHz mono
  08-capcut/audio/sfx-gabung.wav      efek terpisah, 48 kHz mono (vo + sfx = campuran sebelum master)
  08-capcut/teks.json                 manifes untuk capcut_draft.py
  08-capcut/<slug>.id.srt             UTF-8 tanpa BOM

Manifes (detik):
  video:    [{"path": "08-capcut/video-dasar/bab0.mp4", "start": 0.0, "duration": 78.02, "bab": "0"}]
  audio:    [{"name": "vo", "path": "08-capcut/audio/vo-gabung.wav", "start": 0.0, "duration": 1032.17}]
  overlays: []  # opsional: {"name", "path" PNG RGBA, "start", "duration", "x", "y", "scale"}
  texts:    []  # opsional: {"text", "start", "duration", "color", "size", "x", "y"}

Catatan: video bab masih membawa teks yang dibakar. Video-dasar tanpa teks butuh mode khusus di adegan + render ulang.
Butuh Python 3, numpy, scipy, ffmpeg di PATH.
"""
import json, os, shutil, subprocess, sys
import numpy as np
from scipy.io import wavfile

if len(sys.argv) < 2:
    sys.exit(__doc__)
EP = os.path.abspath(sys.argv[1])
cfg = json.load(open(os.path.join(EP, "episode.json"), encoding="utf-8"))
FPS = cfg.get("fps", 30)
slug = cfg["slug"]
fr = json.load(open(os.path.join(EP, "06-final", "frame.json")))
C = os.path.join(EP, "08-capcut")
SR = 48000
for d in ("video-dasar", "audio", "overlay-png"):
    os.makedirs(os.path.join(C, d), exist_ok=True)


def baca(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def tautkan(src, dst):
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


vo, sfx, video, t = [], [], [], 0.0
for b in cfg["bab"]:
    i = b["id"]
    dur = int(fr[i]) / FPS
    L = round(dur * SR)
    src = os.path.join(EP, "05-adegan", f"bab{i}", f"bab{i}-video.mp4")
    dst = os.path.join(C, "video-dasar", f"bab{i}.mp4")
    tautkan(src, dst)
    for nama, acc in (("vo", vo), ("sfx", sfx)):
        x = baca(os.path.join(EP, "05-adegan", f"bab{i}", "audio", f"bab{i}-{nama}.wav"))
        acc.append(np.pad(x, (0, max(0, L - len(x))))[:L])
    video.append({"path": f"08-capcut/video-dasar/bab{i}.mp4", "start": round(t, 3),
                  "duration": round(dur, 3), "bab": i, "judul": b["judul"]})
    t += dur

for nama, acc in (("vo", vo), ("sfx", sfx)):
    x = np.concatenate(acc)
    wavfile.write(os.path.join(C, "audio", f"{nama}-gabung.wav"), SR, x.astype(np.float32))
    assert abs(len(x) / SR - t) < .01, (nama, len(x) / SR, t)

man = {"fps": FPS, "width": 1920, "height": 1080, "video": video,
       "audio": [{"name": n, "path": f"08-capcut/audio/{n}-gabung.wav", "start": 0.0, "duration": round(t, 3)}
                 for n in ("vo", "sfx")],
       "overlays": [], "texts": []}
tambah = os.path.join(C, "tambahan.json")   # {"overlays": [...], "texts": [...]} ditulis tangan; tidak ditimpa
if os.path.exists(tambah):
    x = json.load(open(tambah, encoding="utf-8"))
    man.update({k: x.get(k, []) for k in ("overlays", "texts")})
json.dump(man, open(os.path.join(C, "teks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
srt = open(os.path.join(EP, "06-final", f"{slug}.id.srt"), encoding="utf-8-sig").read()
open(os.path.join(C, f"{slug}.id.srt"), "w", encoding="utf-8", newline="").write(srt)
print(f"{len(video)} bab · {t:.2f} dtk ({int(t // 60)}:{t % 60:05.2f}) -> {C}")
print("Lanjut: python alat/capcut_draft.py \"<folder episode>\" --nama \"<slug>-capcut\"")
