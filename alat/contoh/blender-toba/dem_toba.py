"""Unduh ubin Terrarium (SRTM) Toba -> 03-aset/data/toba.npz + cek PNG. Kredit: Terrain Tiles (Mapzen / AWS Open Data; SRTM)."""
import os, sys
import numpy as np
from PIL import Image
SINI = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(os.path.dirname(SINI))
sys.path.insert(0, os.environ.get("YTZERO_ALAT", os.path.join(os.path.dirname(EP), "#YTZero", "alat")))
import panggang_dem as D
D.EP = os.path.join(EP, "03-aset", "data")  # cache ubin: 03-aset/data/aset/dem/ubin
W = dict(lon0=98.35, lon1=99.35, lat0=2.15, lat1=3.10)
g = D.ambil(W, 12, 1800, 1712)
g[g < 0] = 900  # 4 piksel rusak di data ubin
danau = float(np.median(g[(g > 895) & (g < 915)]))
assert 899 < danau < 912 and 1900 < g.max() < 2600, (danau, g.max())
from PIL import ImageDraw, ImageFilter
# danau = bidang rata 900 m yang tersambung ke satu titik di utara; Samosir = poligon (piksel grid 1800x1712)
datar = Image.fromarray(np.where(np.abs(g - 900) <= 1.0, 255, 0).astype(np.uint8)).copy()
ImageDraw.floodfill(datar, (500, 450), 128)
air = np.asarray(datar) == 128
poli = [(690,590),(800,625),(960,720),(1040,850),(1100,980),(1200,1100),(1200,1180),(1135,1185),(1040,1202),(950,1212),(870,1192),(810,1140),(760,1082),(715,1068),(680,1000),(645,940),(615,860),(600,820),(605,760),(615,660),(650,625)]
pm = Image.new("L", (1800, 1712)); ImageDraw.Draw(pm).polygon(poli, fill=255)
# sisi timur poligon longgar; isian dari tengah pulau membuang potongan daratan utama
pulau = Image.fromarray(np.where((np.asarray(pm) > 0) & (g > 900.5), 255, 0).astype(np.uint8)).copy()
ImageDraw.floodfill(pulau, (850, 900), 128)
samosir = np.asarray(pulau) == 128
air = np.asarray(Image.fromarray(((air | samosir | (np.asarray(pm) > 0) & (g <= 901.5)) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
assert 0.12 < air.mean() < 0.35, air.mean()
luas = samosir.sum() * (111.2 / 1800) * (105.0 / 1712)
assert 500 < luas < 850, luas  # Samosir +- 630 km2
np.savez_compressed(os.path.join(D.EP, "toba.npz"), g=g, air=air, samosir=samosir)
print("luas samosir km2", round(float(luas)), "air", round(float(air.mean()), 3))
Image.fromarray((D.hillshade(g, W) * 255).astype(np.uint8)).save(os.path.join(D.EP, "cek-toba.png"))
print(g.shape, g.min(), g.max(), "danau", danau)
