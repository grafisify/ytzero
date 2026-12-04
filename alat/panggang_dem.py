#!/usr/bin/env python3
"""panggang_dem.py — unduh ubin ketinggian terbuka (Terrarium, AWS "Terrain Tiles": darat SRTM, laut GEBCO/ETOPO) dan gabungkan.
  ambil(wil, z, gw, gh) -> grid float32 meter (negatif = bawah laut), baris 0 = utara. Cache ubin di 03-aset/data/dem/ubin/.
Kredit wajib: Terrain Tiles (Mapzen / AWS Open Data; SRTM, GEBCO)."""
import math, os, urllib.request, ssl
import numpy as np
from PIL import Image
EP = os.getcwd()   # jalankan dari folder episode
URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
def tx(lon, Z): return (lon + 180) / 360 * 2 ** Z
def ty(lat, Z): r = math.radians(lat); return (1 - math.asinh(math.tan(r)) / math.pi) / 2 * 2 ** Z
def ubin(x, y, Z):
    p = os.path.join(EP, "03-aset", "data", "dem", "ubin", f"{Z}-{x}-{y}.png")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        import subprocess; subprocess.run(["curl", "-sL", "-o", p, URL.format(z=Z, x=x, y=y)], check=True)
    a = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
def ambil(W, Z, GW, GH):
    x0, x1 = int(tx(W["lon0"], Z)), int(tx(W["lon1"], Z)); y0, y1 = int(ty(W["lat1"], Z)), int(ty(W["lat0"], Z))
    mos = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): mos[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = ubin(x, y, Z)
    lon = np.linspace(W["lon0"], W["lon1"], GW); lat = np.linspace(W["lat1"], W["lat0"], GH)
    px = (np.array([tx(v, Z) for v in lon]) - x0) * 256 - .5; py = (np.array([ty(v, Z) for v in lat]) - y0) * 256 - .5
    X, Y = np.meshgrid(px, py); xi = np.clip(np.floor(X).astype(int), 0, mos.shape[1] - 2); yi = np.clip(np.floor(Y).astype(int), 0, mos.shape[0] - 2)
    fx = np.clip(X - xi, 0, 1); fy = np.clip(Y - yi, 0, 1)
    return (mos[yi, xi] * (1 - fx) * (1 - fy) + mos[yi, xi + 1] * fx * (1 - fy) + mos[yi + 1, xi] * (1 - fx) * fy + mos[yi + 1, xi + 1] * fx * fy).astype(np.float32)
def sel_m(g, W): return (W["lon1"] - W["lon0"]) / g.shape[1] * 111320 * math.cos(math.radians((W["lat0"] + W["lat1"]) / 2)), (W["lat1"] - W["lat0"]) / g.shape[0] * 110540
def hillshade(g, W, az=315, alt=38, zf=2.0):
    dx_m, dy_m = sel_m(g, W); gy, gx = np.gradient(g * zf, dy_m, dx_m); slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(gy, -gx)
    a = math.radians(360 - az + 90); al = math.radians(alt)
    return np.clip(np.sin(al) * np.cos(slope) + np.cos(al) * np.sin(slope) * np.cos(a - aspect), 0, 1)
