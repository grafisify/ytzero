#!/usr/bin/env python3
"""transkrip.py <folder_episode> [id_bab ...] [--model medium]
VO tiap bab (episode.json -> bab[].vo, file di <ep>/02-audio/vo/) -> <ep>/02-audio/transkrip/vo-<id>.json
Isi: [{t0, t1, teks, kata: [{w, t0, t1}]}]  (waktu per kata; dipakai audio_lib.py, banding.py, final.py).
Butuh: pip install faster-whisper. CPU: ±1–2x durasi audio untuk model medium."""
import json, os, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("ep"); ap.add_argument("bab", nargs="*"); ap.add_argument("--model", default="medium"); ap.add_argument("--bahasa", default="id")
a = ap.parse_args(); EP = os.path.abspath(a.ep); cfg = json.load(open(os.path.join(EP, "episode.json"), encoding="utf-8"))
from faster_whisper import WhisperModel
m = WhisperModel(a.model, device="cpu", compute_type="int8"); os.makedirs(os.path.join(EP, "02-audio", "transkrip"), exist_ok=True)
for b in cfg["bab"]:
    if a.bab and b["id"] not in a.bab: continue
    src = os.path.join(EP, "02-audio", "vo", b["vo"])
    if not os.path.exists(src): print(b["id"], "VO belum ada:", src); continue
    segs, _ = m.transcribe(src, language=a.bahasa, word_timestamps=True, vad_filter=False, beam_size=5)
    out = [{"t0": s.start, "t1": s.end, "teks": s.text.strip(), "kata": [{"w": w.word.strip(), "t0": round(w.start, 3), "t1": round(w.end, 3)} for w in s.words]} for s in segs]
    json.dump(out, open(os.path.join(EP, "02-audio", "transkrip", f"vo-{b['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(b["id"], "OK", len(out), "segmen, %.1f dtk" % (out[-1]["t1"] if out else 0), flush=True)
