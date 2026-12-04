#!/usr/bin/env python3
"""panggang_jatim.py — relief Jawa Timur (Sidoarjo–Arjuno-Welirang–Selat Madura) dari DATA KETINGGIAN ASLI -> 03-aset/data/relief-jatim.js (window.JATIM)
Darat = SRTM, laut = GEBCO (Terrain Tiles, Mapzen/AWS Open Data). SRTM direkam tahun 2000: kolam lumpur Lusi (2006) TIDAK ada di data,
jadi kolam + tanggul digambar di tekstur sebagai PERKIRAAN letak (dicatat di kredit layar). Lampu kota: ILUSTRASI.
Cek mata: 03-aset/data/dem/cek-jatim.jpg (puncak gunung dicetak ke konsol untuk dibandingkan dengan tinggi resmi)."""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, os.environ.get('YTZERO_ALAT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
import panggang_dem as D

W = dict(lon0=112.20, lon1=113.20, lat0=-8.10, lat1=-7.10)
VE = 3.0; AZ, ALT = 300.0, 26.0; GW, GH = 1024, 1024; TW, TH = 2048, 2048
GUNUNG = {"Arjuno": (112.589, -7.765, 3339), "Welirang": (112.574, -7.725, 3156), "Penanggungan": (112.619, -7.615, 1653), "Kelud": (112.308, -7.930, 1731)}
KOTA = [(112.75, -7.27, 6, 1.0), (112.72, -7.45, 3, .7), (112.65, -7.16, 3, .6), (112.90, -7.645, 2.5, .55), (112.79, -7.60, 1.8, .45), (112.43, -7.47, 2.5, .5),
        (112.63, -7.98, 5, .85), (112.52, -7.87, 2, .4), (112.69, -7.54, 1.4, .35), (112.58, -7.41, 2, .45), (112.69, -7.65, 1.6, .35), (113.10, -7.75, 2, .4)]
# kolam lumpur Lusi + tanggul: PERKIRAAN letak (pusat kawah ±112,711 BT / 7,527 LS; luas ±7 km²)
KOLAM = [(112.6990, -7.5150), (112.7060, -7.5118), (112.7160, -7.5112), (112.7235, -7.5135), (112.7272, -7.5200), (112.7283, -7.5290), (112.7268, -7.5372), (112.7215, -7.5425), (112.7120, -7.5440), (112.7030, -7.5430), (112.6975, -7.5385), (112.6958, -7.5300), (112.6962, -7.5215)]
KAWAH = (112.7111, -7.5275)

def hex3(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
def tanjak(v, titik):
    xs = [p[0] for p in titik]; cs = np.stack([hex3(p[1]) for p in titik]); return np.stack([np.interp(v, xs, cs[:, k]) for k in range(3)], -1)
def b64(a): return base64.b64encode(a.tobytes()).decode()
def ij(lon, lat, w, h): return (lon - W["lon0"]) / (W["lon1"] - W["lon0"]) * w, (W["lat1"] - lat) / (W["lat1"] - W["lat0"]) * h

def main():
    EP = D.EP; out = os.path.join(EP, "03-aset", "data"); os.makedirs(out, exist_ok=True)
    npy = os.path.join(EP, "03-aset", "data", "dem", "jatim.npy")
    if os.path.exists(npy): g = np.load(npy)
    else: g = D.ambil(W, 12, GW, GH); np.save(npy, g)
    print("grid", g.shape, "min", round(float(g.min())), "max", round(float(g.max())))
    lon = np.linspace(W["lon0"], W["lon1"], GW); lat = np.linspace(W["lat1"], W["lat0"], GH); LO, LA = np.meshgrid(lon, lat)
    for n, (lo, la, hr) in GUNUNG.items():                                   # cek: puncak data di radius 3 km vs tinggi resmi
        m = np.hypot((LO - lo) * 110.4, (LA - la) * 110.6) < 3; j, i = np.unravel_index(np.argmax(np.where(m, g, -1e9)), g.shape)
        print(f"  {n:13s} data {g[j, i]:6.0f} m @ {lon[i]:.3f},{lat[j]:.3f}   resmi {hr} m")
    # laut = komponen besar g<=0 (tambak pesisir ±0 m bukan laut); dataran rendah dihaluskan (garis artefak SRTM)
    lab, nl = ndi.label(ndi.binary_opening(g <= 0.5, iterations=2)); uk = ndi.sum(np.ones_like(g), lab, range(1, nl + 1))
    laut = np.isin(lab, 1 + np.flatnonzero(uk > 4000)); darat = ~laut
    hal = ndi.gaussian_filter(g, 3); kr = sstep = np.clip((g - 30) / 120, 0, 1)
    g = np.where(darat, np.maximum(hal * (1 - kr) + g * kr, 1.0), np.minimum(g, -1.0)).astype(np.float32)
    gt = np.asarray(Image.fromarray(g).resize((TW, TH), Image.BICUBIC)); dt = np.asarray(Image.fromarray(darat.astype(np.float32)).resize((TW, TH), Image.BILINEAR)) > .5
    tl = np.maximum(gt, 0); hs = D.hillshade(tl, W, az=AZ, alt=ALT + 10, zf=VE)
    ao = np.clip(.5 + (tl - ndi.gaussian_filter(tl, 18)) / 220, 0, 1); ao2 = np.clip(.5 + (tl - ndi.gaussian_filter(tl, 4)) / 60, 0, 1)
    alb = tanjak(tl, [(0, "#25364c"), (40, "#2a3c53"), (300, "#35485f"), (900, "#45566b"), (1800, "#5c6878"), (3000, "#7a828c")])
    rgb = alb * ((.38 + .22 * ao + .14 * ao2) + 1.0 * hs * .9)[..., None]
    rgb += hex3("#CFE0F2") * (np.clip(hs - .62, 0, 1) ** 1.6 * .45)[..., None]
    dl = -np.minimum(gt, 0)
    dasar = tanjak(dl, [(0, "#2f5f80"), (20, "#24506f"), (60, "#1a3c5a"), (200, "#0f2540")]) * .9
    rgb = np.where(dt[..., None], rgb, dasar)
    # lampu kota (ilustrasi)
    rapat = np.zeros_like(g)
    for plon, plat, sig, bb in KOTA: rapat += bb * np.exp(-(((LO - plon) * 110.4) ** 2 + ((LA - plat) * 110.6) ** 2) / (2 * sig * sig))
    dxm, dym = D.sel_m(g, W); gy, gx = np.gradient(np.maximum(g, 0), dym, dxm); lr = np.degrees(np.arctan(np.hypot(gx, gy)))
    rapat = rapat * np.exp(-(ndi.gaussian_filter(lr, 1.5) / 7) ** 2) * darat * (g < 700)
    kol = Image.new("L", (GW, GH), 0); ImageDraw.Draw(kol).polygon([ij(a, b, GW, GH) for a, b in KOLAM], fill=255); kolm = np.asarray(kol) > 0
    rapat *= ~ndi.binary_dilation(kolm, iterations=3)                         # tidak ada permukiman di dalam kolam
    r = np.random.default_rng(20060529); n = 30000; gum = ndi.gaussian_filter(r.random(g.shape), 2.2); gum = (gum - gum.min()) / (gum.max() - gum.min())
    p = (rapat ** 1.6 * (.25 + 1.5 * gum) ** 2.2).ravel(); p /= p.sum(); idx = r.choice(p.size, n, p=p); yy, xx = np.divmod(idx, GW)
    lampu = np.zeros(n, dtype=[("x", "<u2"), ("y", "<u2"), ("b", "u1")]); lampu["x"] = (xx + r.random(n)) / GW * 65535; lampu["y"] = (yy + r.random(n)) / GH * 65535; lampu["b"] = np.clip(r.gamma(2.2, .19, n), .12, 1) * 255
    pend = np.asarray(Image.fromarray(ndi.gaussian_filter(rapat, 3)).resize((TW, TH), Image.BICUBIC)); pend = np.clip(pend / pend.max(), 0, 1) ** 1.3
    rgb += hex3("#FFA450") * (pend ** 1.5 * .15 * dt)[..., None]
    # kolam lumpur (perkiraan): kelabu-cokelat, tanggul terang tipis
    ki = Image.new("L", (TW, TH), 0); dk = ImageDraw.Draw(ki); poly = [ij(a, b, TW, TH) for a, b in KOLAM]; dk.polygon(poly, fill=255)
    km = np.asarray(ki.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(1.2))) / 255.0
    tg = Image.new("L", (TW, TH), 0); ImageDraw.Draw(tg).line(poly + [poly[0]], fill=255, width=3); tgm = np.asarray(tg) / 255.0
    lumpur = hex3("#5b5049") * (.85 + .3 * ndi.gaussian_filter(r.random((TH, TW)), 3)[..., None] * 3 - .45)
    rgb = rgb * (1 - km[..., None]) + lumpur * km[..., None]
    rgb = rgb * (1 - tgm[..., None] * .8) + hex3("#a89a88") * tgm[..., None] * .8
    rgb = np.clip(rgb, 0, 1) ** (1 / 1.05)
    buf = io.BytesIO(); im = Image.fromarray((rgb * 255).astype(np.uint8)); im.save(buf, "JPEG", quality=90, subsampling=0)
    im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(EP, "03-aset", "data", "dem", "cek-jatim.jpg"), quality=88)
    m = g[::2, ::2]
    o = dict(W, w=m.shape[1], h=m.shape[0], VE=VE, dem=b64(np.clip(np.round((m + 2500) * 10), 0, 65535).astype("<u2")), tex="data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(),
             lampu=b64(lampu), nlampu=n, kolam=KOLAM, kawah=KAWAH)
    f = os.path.join(out, "relief-jatim.js"); open(f, "w").write("window.JATIM=" + json.dumps(o) + ";\n"); print("ditulis", f, f"{os.path.getsize(f) / 1e6:.1f} MB")

if __name__ == "__main__": main()
