"""Shot uji 3D: Samosir terangkat dari dasar Danau Toba (SKEMA; tegak x2,5; angkat +-700 m, de Silva dkk. 2015).
blender -b -P shot_samosir.py -- <folder_keluar> still 1,150,240   |   ... -- <folder_keluar> anim"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umum import *

sc = adegan_kosong()
darat = bahan("darat", .92); danau = bahan("danau", .14, (.004, .026, .036), riak=True)
dasar = np.where(sam, 880, g)
mesh("sumatra", dasar, np.ones_like(sam), c, darat)
naik = np.where(sam, g, 880).astype(np.float32)
sbs = sam.copy()
for ax in (0, 1):
    for s in (1, -1): sbs |= np.roll(sam, s, ax)
o, ada = mesh("samosir", naik, sbs, c, darat)
turun = np.where(sam, np.minimum(g - 700, 893 - (g.max() - g) * .004), 880).astype(np.float32)
o.shape_key_add(name="Basis"); kk = o.shape_key_add(name="tenggelam")
co = np.empty(len(ada) * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
co[:, 2] = (turun.ravel()[ada] - AIR) / 1000 * VE; kk.data.foreach_set("co", co.ravel())
mesh("air", np.full_like(g, AIR + 1.5), air, None, danau, langkah=2)

kunci(kk, "value", [(1, 1.0), (45, 1.0), (200, 0.0)])

langit_matahari(sc)
kamera(sc, (-3.5, -1.5, .4), lambda u: (148 + 22 * u, 21 + 5 * u, 88 - 20 * u))
render(sc)
