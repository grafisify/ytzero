"""Shot uji 3D 2: letusan +-74 ribu tahun lalu, atap kaldera runtuh (SKEMA/ILUSTRASI penuh: bentuk gunung purba,
kolom abu, dan retakan tidak diketahui; garis kaldera dari danau sekarang; tegak x2,5; runtuh +-2 km).
blender -b -P shot_kaldera.py -- <folder_keluar> still 30,130,240   |   ... -- <folder_keluar> anim"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umum import *
from mathutils import noise

def kabur(a, r, ulang=3):
    for _ in range(ulang):
        for ax in (0, 1):
            k = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), axis=ax, dtype=np.float64)
            n = a.shape[ax]; a = ((k.take(range(2 * r + 1, 2 * r + 1 + n), ax) - k.take(range(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a
inti = (air | sam).astype(np.float32)
topeng = np.clip(kabur(inti, 14) * 1.7 - .25, 0, 1)           # 1 = di dalam kaldera
lebar = kabur(inti, 70)
# sebelum: dataran tinggi bergunung rendah (skema) ; sesudah: lantai runtuh, belum ada danau maupun Samosir
sebelum = g * (1 - topeng) + topeng * (1250 + 1000 * lebar + 260 * (n1 - .5) + 90 * (n2 - .5) + 25 * n3)
sesudah = g * (1 - topeng) + topeng * (-150 + 220 * (n1 - .5) + 120 * (n2 - .5) + 30 * n3)
sesudah = np.where(inti > 0, np.minimum(sesudah, 250), sesudah).astype(np.float32)
tepi = np.clip(1 - np.abs(topeng - .55) / .30, 0, 1)
retak = (tepi * np.clip((derau(7, 7) - .56) * 5, 0, 1) + topeng * np.clip((derau(5, 9) - .83) * 6, 0, 1) * .4).astype(np.float32)
warna = c.copy()
warna = campur(warna, (.040, .075, .025), topeng * .75 * (.5 + n2))

sc = adegan_kosong()
darat = bahan("darat", .93, jauh=(150, 400, .85), tepi=(120, 160))
# petak data diperluas dengan cermin supaya cakrawala tidak berupa piringan (di luar petak = isian, bukan geografi)
PY, PX = H - 8, W - 8
lebarkan = lambda a: np.pad(a, [(PY, PY), (PX, PX)] + [(0, 0)] * (a.ndim - 2), mode="reflect")
dX, dY = X[1] - X[0], Y[1] - Y[0]
XL = (X[0] + dX * np.arange(-PX, W + PX)).astype(np.float32); YL = (Y[0] + dY * np.arange(-PY, H + PY)).astype(np.float32)
sebelum, sesudah, warna, retak = map(lebarkan, (sebelum.astype(np.float32), sesudah, warna, retak))
retak[:PY] = retak[-PY:] = 0; retak[:, :PX] = retak[:, -PX:] = 0
o, ada = mesh("darat", sebelum, np.ones(sebelum.shape, bool), warna, darat, langkah=4, xs=XL, ys=YL)
o.shape_key_add(name="Basis"); kk = o.shape_key_add(name="runtuh")
co = np.empty(len(ada) * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
co[:, 2] = (sesudah[::4, ::4].ravel()[ada] - AIR) / 1000 * VE; kk.data.foreach_set("co", co.ravel())
kunci(kk, "value", [(1, 0.0), (75, 0.0), (110, .12), (150, .55), (215, 1.0)])

# abu menutupi tanah dan retakan membara
t = darat.node_tree; L = t.links.new; Nd = t.nodes.new; p = t.nodes["Principled BSDF"]
dasar_w = p.inputs["Base Color"].links[0].from_socket
mix = Nd("ShaderNodeMix"); mix.data_type = "RGBA"; L(dasar_w, mix.inputs[6]); mix.inputs[7].default_value = (.085, .078, .072, 1); L(mix.outputs[2], p.inputs["Base Color"])
abu = mix.inputs[0]
for f, v in ((1, 0.0), (60, 0.0), (240, .88)): abu.default_value = v; abu.keyframe_insert("default_value", frame=f)
rgba = np.ones((len(ada), 4), np.float32); rgba[:, :3] = retak[::4, ::4].ravel()[ada][:, None] * np.array((1, .12, .008), np.float32)
o.data.color_attributes.new("bara", "FLOAT_COLOR", "POINT").data.foreach_set("color", rgba.ravel())
a = Nd("ShaderNodeAttribute"); a.attribute_name = "bara"; L(a.outputs["Color"], p.inputs["Emission Color"])
es = p.inputs["Emission Strength"]
for f, v in ((1, 0.0), (35, 0.0), (70, 2.6), (170, 2.2), (240, 1.2)): es.default_value = v; es.keyframe_insert("default_value", frame=f)

# gumpalan abu: bola berderau, tepi tembus, dasar berpijar; posisi dihitung tiap frame
def bahan_abu():
    m = bpy.data.materials.new("abu"); m.use_nodes = True; m.surface_render_method = "DITHERED"; t = m.node_tree; L = t.links.new; Nd = t.nodes.new
    p = t.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 1; p.inputs["Specular IOR Level"].default_value = 0
    oi = Nd("ShaderNodeObjectInfo"); sp = Nd("ShaderNodeSeparateColor"); L(oi.outputs["Color"], sp.inputs[0])   # R = terang, G = pijar, B = pekat
    geo = Nd("ShaderNodeNewGeometry")
    nz = Nd("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .55; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = .68; L(geo.outputs["Position"], nz.inputs["Vector"])
    def op(jenis, a, b):
        n = Nd("ShaderNodeMath"); n.operation = jenis
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    terang = op("MULTIPLY", sp.outputs[0], op("ADD", .35, op("MULTIPLY", nz.outputs["Fac"], 1.3)))
    cb = Nd("ShaderNodeCombineColor"); L(terang, cb.inputs[0]); L(op("MULTIPLY", terang, .90), cb.inputs[1]); L(op("MULTIPLY", terang, .82), cb.inputs[2]); L(cb.outputs[0], p.inputs["Base Color"])
    b = Nd("ShaderNodeBump"); b.inputs["Strength"].default_value = .9; b.inputs["Distance"].default_value = .9; L(nz.outputs["Fac"], b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    p.inputs["Emission Color"].default_value = (1, .20, .025, 1)
    L(op("MULTIPLY", sp.outputs[1], op("POWER", nz.outputs["Fac"], 4.0)), p.inputs["Emission Strength"])
    lw = Nd("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5
    muka = op("SUBTRACT", 1.0, lw.outputs["Facing"])
    al = op("MULTIPLY", op("POWER", muka, 1.4), op("ADD", -.2, op("MULTIPLY", nz.outputs["Fac"], 3.2)))
    al = op("MULTIPLY", op("MINIMUM", op("MAXIMUM", al, 0.0), 1.0), sp.outputs[2]); L(al, p.inputs["Alpha"])
    return m
mab = bahan_abu(); bentuk = []
for k in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); u = bpy.context.object
    for v in u.data.vertices:
        q = v.co * 1.7 + Vector((k * 7.3, 0, 0))
        v.co *= 1 + .42 * noise.fractal(q, 1, 2, 4) + .22 * abs(noise.noise(q * 2.6))
    for poli in u.data.polygons: poli.use_smooth = True
    u.data.materials.append(mab); bentuk.append(u.data); bpy.data.objects.remove(u)

rng = np.random.default_rng(74)
yy, xx = np.nonzero(retak[PY:-PY, PX:-PX] > .6); pilih = rng.choice(len(xx), 7, replace=False)
lubang = [(float(X[xx[i]]), float(Y[yy[i]])) for i in pilih]
lubang[0] = (-3.0, -2.0)                                        # kolom utama (skema)
puf = []
def tambah(jumlah, vent, awal, akhir, tinggi, jari, utama):
    for i in range(jumlah):
        lahir = awal + (akhir - awal) * (i + rng.random()) / jumlah
        ob = bpy.data.objects.new("puf", bentuk[int(rng.integers(5))]); sc.collection.objects.link(ob); ob.visible_shadow = utama and i % 3 == 0
        ob.rotation_euler = tuple(rng.random(3) * 6.28)
        puf.append((ob, lahir, vent, tinggi * (.82 + .36 * rng.random()), jari * (.7 + .6 * rng.random()), rng.random() * 6.283, rng.random(), utama))
tambah(620, lubang[0], 38, 182, 38.0, .80, True)
tambah(200, lubang[0], 38, 140, 26.0, .72, True)
for v in lubang[1:]: tambah(45, v, 55 + rng.random() * 40, 160, 7.0 + 5 * rng.random(), .55, False)

def gerak(scene, *_):
    f = scene.frame_current
    for ob, lahir, (vx, vy), H, R, sudut, acak, utama in puf:
        umur = (f - lahir) / 30.0
        if umur < 0: ob.hide_render = ob.hide_viewport = True; continue
        ob.hide_render = ob.hide_viewport = False
        naik = 1 - np.exp(-umur / (1.15 if utama else .9))
        z = -.5 + H * naik
        payung = max(0.0, (naik - .72) / .28)
        sebar = (1.0 + 3.0 * naik) * acak ** .5 * (1 if utama else .45) + (payung ** 1.2) * (5 + 24 * acak) * (1 if utama else .2) + max(0, umur - 2.5) * 2.2 * acak
        r = R * (.45 + 2.0 * naik + 1.1 * payung + .12 * umur)
        angin = max(0, umur - 1.0) * 5.5 * naik                   # angin membawa payung ke barat laut
        ob.location = (vx + np.cos(sudut) * sebar - angin, vy + np.sin(sudut) * sebar * .8 + angin * .8, z - payung * 2.2 * acak)
        ob.scale = (r, r, r * (1 - .45 * payung))
        ob.rotation_euler.z = sudut + umur * .35 * (acak - .5)
        pijar = 14 * max(0.0, 1 - umur / .75) ** 2
        terang = .085 + .24 * naik * (.55 + .45 * acak)
        pekat = min(1.0, umur * 5) * (1 - .35 * payung)
        if not utama: pekat *= min(1.0, max(0.0, 2.4 - umur))                  # semburan samping memudar
        if f > 175 and naik < .8: pekat *= max(0.0, 1 - (f - 175) / 45)        # letusan mereda, lantai kaldera tersingkap
        if pekat < .02: ob.hide_render = ob.hide_viewport = True
        ob.color = (terang, pijar if pekat > .5 else pijar * pekat, pekat, 1)
bpy.app.handlers.frame_change_pre.append(gerak)

mt = langit_matahari(sc)
mt.data.color = (1, .80, .58)
# langit dan kabut meredup bersama saat abu menutup
kb = next(n for n in t.nodes if n.type == "EMISSION").inputs["Strength"]
for f, v in ((1, 1.0), (60, 1.0), (240, .45)): kb.default_value = v; kb.keyframe_insert("default_value", frame=f)
bg = sc.world.node_tree.nodes["Background"].inputs["Strength"]
for f, v in ((1, 1.0), (60, 1.0), (240, .45)): bg.default_value = v; bg.keyframe_insert("default_value", frame=f)
kunci(mt.data, "energy", [(1, 5.8), (60, 5.8), (240, 4.2)])
pj = bpy.data.lights.new("pijar", "POINT"); pj.color = (1, .35, .08); pj.shadow_soft_size = 4; pj.use_shadow = False
po = bpy.data.objects.new("pijar", pj); sc.collection.objects.link(po); po.location = (lubang[0][0] + 4, lubang[0][1] - 5, 3)
kunci(pj, "energy", [(1, 0.0), (36, 0.0), (60, 9000.0), (240, 5000.0)])
kamera(sc, (-3.0, -1.0, 10.0), lambda u: (150 + 20 * u, 18 + 10 * u, 125 + 55 * u), lensa=36)
sc.frame_set(1)
render(sc)
