#!/usr/bin/env python3
"""Suara gempa asli (ciri khas channel): rekaman seismograf dipercepat sampai masuk rentang dengar.
  sonifikasi.py ambil <folder_episode> <nama> <waktu_UTC> [--stasiun IU.CHTO,II.COCO,AU.XMIS] [--menit 60]
      unduh komponen vertikal (BHZ) dari EarthScope/IRIS (FDSN) -> <ep>/03-03-aset/seismik/<nama>-<NET.STA>.mseed
      contoh: sonifikasi.py ambil ep01-x 1994 1994-06-02T18:17:34
  sonifikasi.py buat <file.mseed> <keluaran.wav> [--mulai 60] [--durasi 2400] [--cepat 240]
      -> wav 44,1 kHz; panjang = durasi/cepat detik. Nama keluaran yang dibaca audio_lib: 03-aset/seismik/sonif-<label>.wav
Aturan: waktu gempa dalam UTC dari katalog (USGS/NOAA/BMKG); catat jaringan+stasiun untuk kredit ("data EarthScope (IRIS) Data Services").
Stasiun yang sering ada datanya di sekitar Indonesia: IU.CHTO (Chiang Mai), II.COCO (Cocos), AU.XMIS (Christmas), II.PALK (Sri Lanka),
IU.CTAO, II.KAPI (Sulawesi), GE.* (GFZ, klien "GFZ"). Data sebelum ±1990 jarang tersedia: jangan memalsukan, pakai gemuruh sintetis dan jangan sebut "rekaman asli".
Butuh: pip install obspy scipy numpy."""
import sys, os, argparse
import numpy as np
ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
a1 = sp.add_parser("ambil"); a1.add_argument("ep"); a1.add_argument("nama"); a1.add_argument("waktu"); a1.add_argument("--stasiun", default="IU.CHTO,II.COCO,AU.XMIS,II.PALK,II.KAPI,IU.CTAO"); a1.add_argument("--menit", type=float, default=60); a1.add_argument("--klien", default="EARTHSCOPE")
a2 = sp.add_parser("buat"); a2.add_argument("mseed"); a2.add_argument("wav"); a2.add_argument("--mulai", type=float, default=60); a2.add_argument("--durasi", type=float, default=2400); a2.add_argument("--cepat", type=float, default=240); a2.add_argument("--gain", type=float, default=.9)
a = ap.parse_args()
if a.cmd == "ambil":
    from obspy import UTCDateTime
    from obspy.clients.fdsn import Client
    t = UTCDateTime(a.waktu)
    try: cl = Client(a.klien)
    except Exception: cl = Client("IRIS")   # obspy lama belum kenal nama EARTHSCOPE
    d = os.path.join(os.path.abspath(a.ep), "03-aset", "seismik"); os.makedirs(d, exist_ok=True)
    for ns in a.stasiun.split(","):
        n, s = ns.split(".")
        try:
            st = cl.get_waveforms(n, s, "*", "BHZ", t - 60, t + a.menit * 60); f = os.path.join(d, f"{a.nama}-{n}.{s}.mseed"); st.write(f, format="MSEED")
            print("OK", ns, st[0].stats.sampling_rate, "Hz ->", f, flush=True)
        except Exception as e: print("X ", ns, str(e)[:70], flush=True)
else:
    from obspy import read
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    st = read(a.mseed); st.merge(fill_value=0); tr = st[0]
    tr.detrend("linear"); tr.taper(0.02); tr.filter("bandpass", freqmin=0.03, freqmax=8, corners=4)
    sr = tr.stats.sampling_rate; i0 = int(a.mulai * sr); x = tr.data[i0:i0 + int(a.durasi * sr)].astype(float); x /= np.max(np.abs(x)) + 1e-12
    y = resample_poly(x, 44100, int(sr * a.cepat)); n = len(y); f = int(0.15 * 44100); e = np.ones(n); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
    y = np.tanh(1.5 * y * e) / np.tanh(1.5) * a.gain
    wavfile.write(a.wav, 44100, (y * 32767).astype(np.int16)); print(a.wav, round(n / 44100, 2), "dtk · dipercepat", a.cepat, "x")
