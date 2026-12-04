#!/usr/bin/env python3
"""Audio Bab <ID>: salin ke <ep>/02-audio/bab/bab<ID>_audio.py, jalankan dari mana saja: python <ep>/02-audio/bab/bab<ID>_audio.py
Keluaran: <ep>/05-adegan/bab<ID>/audio/bab<ID>.wav, bab<ID>-master.flac, <ep>/05-adegan/bab<ID>/waktu.js (dibaca bab<ID>.js)."""
import sys, os
EP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                 # folder episode
def _kit():   # cari alat: variabel YTZERO, atau folder #YTZero di samping/atas folder episode
    d = EP
    while True:
        for c in (os.environ.get("YTZERO", ""), os.path.join(d, "#YTZero"), d):
            if c and os.path.exists(os.path.join(c, "alat", "audio_lib.py")): return os.path.join(c, "alat")
        if os.path.dirname(d) == d: sys.exit("alat tidak ketemu: set YTZERO=<folder #YTZero>")
        d = os.path.dirname(d)
sys.path.insert(0, _kit())
from audio_lib import *

# jeda: {"awal teks segmen (ejaan transkrip)": detik hening SESUDAH segmen itu}
#   2–3 dtk setelah kalimat berat · 0,8–1,5 dtk ganti adegan · 3–6 dtk bila foto/footage perlu tampil sendiri
B = Bab(EP, "<ID>", intro=2.0, outro=2.5, jeda={
    # "Yang lain tetap tidur": 2.6,
})
kt = B.kata

# --- lapisan suara: maksimal 1 efek per pergantian layar; level di bawah VO (−19 … −33 dB) ---
B.put(B.drone(8) * env(n(8), 2.0, 5.0), 0, -32)                 # dengung pembuka bab
# B.put(B.ombak(9, 7.0) * env(n(9), 1.5, 3.0), 0, -29)          # ombak jauh
# B.put(B.seismo("1994-chto", 420), B.a("Lalu tanah") + .3, -22)  # suara gempa asli (03-aset/seismik/sonif-1994-chto.wav)
# B.put(B.hantam(2.5, 58, 30), B.a("Ahli gempa") + 2.2, -19)    # hantaman rendah untuk kartu/judul
# B.put(B.klik(900), kt("pancer"), -26)                         # ketuk kecil saat label/angka penting muncul
# for k in range(4): B.put(B.detak(), B.a("12 tahun") + .2 + k * .55, -25 if k % 2 == 0 else -28)
d = min(8, B.dur); B.put(B.drone(d) * env(n(d), 2.0, 2.5), B.dur - d, -30)   # dengung penutup bab

# B.sfx("foley-paper-slide", t_geser, -21)                    # sfx-kit CC0 (panduan/08): kertas/tulis/waktu/data saja
B.tulis()
