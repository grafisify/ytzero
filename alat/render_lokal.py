#!/usr/bin/env python3
"""render_lokal.py <folder_episode> [--mf PATH/mf.py] [--bab id,id] [--ulang id,id] [--tanpa-gabung] [--slug NAMA]
SATU perintah di komputer ber-GPU (Windows/Mac/Linux): render semua bab yang belum utuh, lalu gabung jadi episode final.
Aman diulang: bab yang videonya sudah utuh (jumlah frame = DUR x fps, selisih <= 2) dilewati. --ulang memaksa render ulang bab tertentu.
Keluaran:
  <ep>/05-adegan/bab<id>/bab<id>-video.mp4     video bisu per bab        <ep>/05-adegan/bab<id>/bab<id>-preview.mp4   + audio bab (untuk ditinjau)
  <ep>/06-final/<slug>-1080p.mp4        episode final, audio dimaster -14 LUFS / TP -1,5 dB (dua lintasan)
  <ep>/06-final/<slug>-720p-ringan.mp4  untuk dikirim/ditinjau     <ep>/06-final/<slug>-lembar.jpg       1 potong tiap 20 dtk
  <ep>/06-final/frame.json              jumlah frame per bab (dibaca final.py)                        <ep>/06-final/render.log
Baris terakhir log: "SEMUA SELESAI" atau "GAGAL: ...".
Kalau dijalankan lewat sambungan jarak jauh yang bisa terputus, jalankan TERLEPAS:
  Windows PowerShell:  Start-Process python -ArgumentList 'alat\\render_lokal.py','ep02-x' -WindowStyle Hidden
  Linux/Mac:           nohup python3 alat/render_lokal.py ep02-x >/dev/null 2>&1 &
Butuh: python3, ffmpeg + ffprobe di PATH, Chrome, plugin motion-format (mf.py)."""
import os, re, subprocess, sys, time, json, argparse
ap = argparse.ArgumentParser(); ap.add_argument("ep"); ap.add_argument("--mf"); ap.add_argument("--bab"); ap.add_argument("--ulang", default=""); ap.add_argument("--tanpa-gabung", action="store_true"); ap.add_argument("--slug")
a = ap.parse_args(); EP = os.path.abspath(a.ep); os.chdir(EP)
cfg = json.load(open("episode.json", encoding="utf-8")); FPS = cfg.get("fps", 30); SLUG = a.slug or cfg.get("slug", "episode")
def cari_mf():
    k = [a.mf, os.environ.get("MF")] + [os.path.join(d, "plugins", "motion-format", "skills", "motion-format", "scripts", "mf.py") for d in (os.path.dirname(EP), os.path.dirname(os.path.dirname(EP)), os.path.expanduser("~"))]
    for p in k:
        if p and os.path.exists(p): return p
    sys.exit("mf.py tidak ketemu: beri --mf PATH atau set variabel MF")
MF = cari_mf(); os.makedirs("06-final", exist_ok=True); LOG = open("06-final/render.log", "a", buffering=1, encoding="utf-8")
def log(*x): s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in x); LOG.write(s + "\n"); print(s, flush=True)
def frames(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", p], capture_output=True, text=True)
    try: return int(r.stdout.strip().strip(","))
    except ValueError: return 0
def dur(i): return float(re.search(r"window.DUR=([0-9.]+)", open(f"05-adegan/bab{i}/waktu.js", encoding="utf-8").read()).group(1))
def utuh(i): n = frames(f"05-adegan/bab{i}/bab{i}-video.mp4"); return n > 0 and abs(n - round(dur(i) * FPS)) <= 2
def ff(*x): subprocess.run(["ffmpeg", "-v", "error", "-y", *x], check=True)
def render(i, paksa):
    v = f"05-adegan/bab{i}/bab{i}-video.mp4"; m = f"05-adegan/bab{i}/audio/bab{i}-master.flac"
    if not os.path.exists(m): raise RuntimeError(f"audio bab {i} belum ada: {m}")
    if utuh(i) and not paksa: log("bab", i, "sudah utuh, dilewati")
    else:
        for coba in (1, 2):
            log("render bab", i, f"(percobaan {coba}, ±{dur(i):.0f} dtk video)")
            with open(f"06-final/render-bab{i}.log", "w") as f: subprocess.run([sys.executable, MF, "render", f"05-adegan/bab{i}", "--tanpa-audio", "--out", f"bab{i}-video.mp4"], stdout=f, stderr=subprocess.STDOUT)
            if utuh(i): break
        else: raise RuntimeError(f"render bab {i} gagal, lihat 06-final/render-bab{i}.log")
        log("bab", i, "selesai,", frames(v), "frame")
    ff("-i", v, "-i", m, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"05-adegan/bab{i}/bab{i}-preview.mp4")
try:
    log("mulai", EP, "· mf:", MF); ids = [b["id"] for b in cfg["bab"]]; pilih = a.bab.split(",") if a.bab else ids; ulang = [x for x in a.ulang.split(",") if x]
    for i in ids:
        if i in pilih: render(i, i in ulang)
    if a.tanpa_gabung or pilih != ids: log("SEMUA SELESAI (tanpa gabung)"); sys.exit(0)
    fr = {i: frames(f"05-adegan/bab{i}/bab{i}-video.mp4") for i in ids}; log("frame per bab:", fr)
    if not all(fr.values()): raise RuntimeError("ada video bab yang hilang")
    json.dump(fr, open("06-final/frame.json", "w"))
    open("06-final/daftar.txt", "w", encoding="utf-8").write("".join(f"file '{EP.replace(os.sep, '/')}/05-adegan/bab{i}/bab{i}-video.mp4'\n" for i in ids))
    ff("-f", "concat", "-safe", "0", "-i", "06-final/daftar.txt", "-c", "copy", "06-final/_video.mp4")
    ins = []; fl = []
    for k, i in enumerate(ids):   # audio tiap bab dipaskan ke panjang videonya (frame/fps) supaya tidak bergeser antarbab
        ins += ["-i", f"05-adegan/bab{i}/audio/bab{i}-master.flac"]; fl.append(f"[{k}:a]aresample=48000,apad,atrim=0:{fr[i] / FPS:.6f},asetpts=N/SR/TB[a{k}]")
    ff(*ins, "-filter_complex", ";".join(fl) + ";" + "".join(f"[a{k}]" for k in range(len(ids))) + f"concat=n={len(ids)}:v=0:a=1[m]", "-map", "[m]", "-ac", "2", "06-final/_audio-raw.flac")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "06-final/_audio-raw.flac", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1]); log("audio sebelum master:", j["input_i"], "LUFS, puncak", j["input_tp"])
    ff("-i", "06-final/_audio-raw.flac", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", "06-final/audio-master.flac")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "06-final/audio-master.flac", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    log("audio master:", re.findall(r"I:\s+(-?[0-9.]+) LUFS", r.stderr)[-1], "LUFS, puncak", re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r.stderr)[-1], "dBTP")
    OUT = f"06-final/{SLUG}-1080p.mp4"
    ff("-i", "06-final/_video.mp4", "-i", "06-final/audio-master.flac", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", OUT)
    os.remove("06-final/_video.mp4"); os.remove("06-final/_audio-raw.flac")
    ff("-i", OUT, "-vf", "scale=1280:720", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-maxrate", "1100k", "-bufsize", "2200k", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", f"06-final/{SLUG}-720p-ringan.mp4")
    tot = sum(fr.values()) / FPS; kol = 8; brs = max(1, -(-int(tot // 20 + 1) // kol))
    ff("-i", OUT, "-vf", f"fps=1/20,scale=384:-1,tile={kol}x{brs}", "-frames:v", "1", f"06-final/{SLUG}-lembar.jpg")
    log("final:", OUT, f"{os.path.getsize(OUT) / 1e6:.0f} MB,", frames(OUT), f"frame = {int(tot // 60)}:{tot % 60:04.1f}")
    log("SEMUA SELESAI")
except Exception as e:
    log("GAGAL:", e); sys.exit(1)
