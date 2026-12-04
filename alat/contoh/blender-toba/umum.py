"""Bagian bersama shot 3D Toba: data relief, warna, mesh, bahan, langit, matahari, kamera, render."""
import bpy, os, sys, math
import numpy as np
from mathutils import Vector
SINI = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(SINI, "..", "..", "03-aset", "data")
KELUAR, MODE, *SISA = sys.argv[sys.argv.index("--") + 1:]
D = np.load(os.path.join(DATA, "toba.npz")); g, air, sam = D["g"].astype(np.float32), D["air"], D["samosir"]
H, W = g.shape; LX, LY, VE, AIR, N = 111.2, 105.0, 2.5, 900.0, 240
X = np.linspace(-LX / 2, LX / 2, W, dtype=np.float32); Y = np.linspace(LY / 2, -LY / 2, H, dtype=np.float32)

def derau(skala, seed):
    r = np.random.default_rng(seed).random((H // skala + 2, W // skala + 2)).astype(np.float32)
    yy, xx = np.arange(H) / skala, np.arange(W) / skala
    yi, xi = yy.astype(int), xx.astype(int); fy, fx = (yy - yi)[:, None], (xx - xi)[None, :]
    a = r[yi][:, xi]; b = r[yi][:, xi + 1]; c = r[yi + 1][:, xi]; d = r[yi + 1][:, xi + 1]
    return ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy).astype(np.float32)

gy, gx = np.gradient(g, LY / H * 1000, LX / W * 1000); curam = np.hypot(gx, gy)
n1, n2, n3 = derau(40, 1), derau(9, 2), derau(3, 3)
def campur(a, b, t): return a + (np.array(b, np.float32) - a) * np.clip(t, 0, 1)[..., None]
# warna linear: hutan tua, ladang/rumput, tanah, batuan, tepi air
c = np.zeros((H, W, 3), np.float32) + np.array((.018, .045, .016), np.float32)
c = campur(c, (.095, .125, .035), (n1 - .42) * 4 + (n2 - .5) * 2 - curam * 2.5)
c = campur(c, (.21, .15, .075), (n2 - .66) * 5 - curam * 2)
c = campur(c, (.115, .092, .068), ((curam - .72) * 2.6 + (n3 - .55) * 1.4 + (n2 - .5)) * .9)
c = campur(c, (.075, .12, .04), (1 - np.abs(g - 904) / 14) * (.4 + n2))   # dataran tepi danau: sawah
c = campur(c, (.05, .085, .035), (880 - g) / 300 * (.5 + n1))                 # dataran rendah luar kaldera
c *= (.72 + .56 * n3)[..., None]

def mesh(nama, z, pakai, warna, mat, langkah=1, xs=X, ys=Y):
    """grid -> mesh; sel dipakai bila ke-4 sudutnya True."""
    z, pakai = z[::langkah, ::langkah], pakai[::langkah, ::langkah]; h, w = z.shape
    sel = pakai[:-1, :-1] & pakai[1:, :-1] & pakai[:-1, 1:] & pakai[1:, 1:]
    j, i = np.nonzero(sel); k = j * w + i
    muka = np.stack([k, k + w, k + w + 1, k + 1], 1)
    ada = np.unique(muka); peta = np.zeros(h * w, np.int64); peta[ada] = np.arange(len(ada)); muka = peta[muka]
    xx, yy = np.meshgrid(xs[::langkah], ys[::langkah])
    v = np.stack([xx.ravel()[ada], yy.ravel()[ada], (z.ravel()[ada] - AIR) / 1000 * VE], 1).astype(np.float32)
    me = bpy.data.meshes.new(nama); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    me.loops.add(muka.size); me.loops.foreach_set("vertex_index", muka.ravel().astype(np.int32))
    me.polygons.add(len(muka)); me.polygons.foreach_set("loop_start", np.arange(0, muka.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(muka), bool)); me.update(calc_edges=True)
    if warna is not None:
        rgba = np.ones((len(ada), 4), np.float32); rgba[:, :3] = warna[::langkah, ::langkah].reshape(-1, 3)[ada]
        me.color_attributes.new("w", "FLOAT_COLOR", "POINT").data.foreach_set("color", rgba.ravel())
    me.materials.append(mat); o = bpy.data.objects.new(nama, me); bpy.context.collection.objects.link(o)
    return o, ada

KABUT = (.30, .42, .56)
def bahan(nama, kasar, warna=None, riak=False, jauh=(52, 165, .82), tepi=(41, 54)):
    m = bpy.data.materials.new(nama); m.use_nodes = True; t = m.node_tree; L = t.links.new; Nd = t.nodes.new
    p = t.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = kasar
    if warna: p.inputs["Base Color"].default_value = (*warna, 1)
    else:
        a = Nd("ShaderNodeAttribute"); a.attribute_name = "w"; L(a.outputs["Color"], p.inputs["Base Color"])
    geo = Nd("ShaderNodeNewGeometry")
    if riak:
        s = Nd("ShaderNodeTexNoise"); s.inputs["Scale"].default_value = 2.2; s.inputs["Detail"].default_value = 3
        b = Nd("ShaderNodeBump"); b.inputs["Strength"].default_value = .22; b.inputs["Distance"].default_value = .12
        L(geo.outputs["Position"], s.inputs["Vector"]); L(s.outputs["Fac"], b.inputs["Height"]); L(b.outputs["Normal"], p.inputs["Normal"])
    # kabut udara: menurut jarak kamera + menutup tepi petak data
    def rentang(sumber, a, b, maks):
        r = Nd("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value = a; r.inputs["From Max"].default_value = b; r.inputs["To Max"].default_value = maks
        L(sumber, r.inputs["Value"]); return r.outputs["Result"]
    cam = Nd("ShaderNodeCameraData"); sk = Nd("ShaderNodeVectorMath"); sk.operation = "MULTIPLY"; sk.inputs[1].default_value = (1, 1, 0)
    L(geo.outputs["Position"], sk.inputs[0]); pj = Nd("ShaderNodeVectorMath"); pj.operation = "LENGTH"; L(sk.outputs[0], pj.inputs[0])
    maks = Nd("ShaderNodeMath"); maks.operation = "MAXIMUM"
    L(rentang(cam.outputs["View Distance"], *jauh), maks.inputs[0]); L(rentang(pj.outputs["Value"], *tepi, 1), maks.inputs[1])
    e = Nd("ShaderNodeEmission"); e.inputs["Color"].default_value = (*KABUT, 1)
    mx = Nd("ShaderNodeMixShader"); L(maks.outputs[0], mx.inputs["Fac"]); L(p.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2])
    L(mx.outputs[0], t.nodes["Material Output"].inputs["Surface"]); return m

def kunci(obj, jalur, pasangan):
    for f, v in pasangan: setattr(obj, jalur, v); obj.keyframe_insert(jalur, frame=f)

def adegan_kosong():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene

def langit_matahari(sc):
    dunia = bpy.data.worlds.new("l"); sc.world = dunia; dunia.use_nodes = True; t = dunia.node_tree
    tc = t.nodes.new("ShaderNodeTexCoord"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Generated"], sx.inputs[0])
    r = t.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*KABUT, 1); e[1].position = .35; e[1].color = (.035, .10, .26, 1)
    m = r.color_ramp.elements.new(.06); m.color = (.50, .47, .45, 1)
    t.links.new(sx.outputs["Z"], r.inputs["Fac"]); t.links.new(r.outputs["Color"], t.nodes["Background"].inputs["Color"])

    mt = bpy.data.lights.new("matahari", "SUN"); mt.energy = 5.8; mt.color = (1, .83, .62); mt.angle = math.radians(1.2)
    mo = bpy.data.objects.new("matahari", mt); sc.collection.objects.link(mo)
    mo.rotation_euler = arah(68, 17).to_track_quat("Z", "Y").to_euler()

    return mo

arah = lambda az, el: Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))

def kamera(sc, sasaran, jalur, lensa=45):
    """jalur(u) -> (azimut, elevasi, jarak); u 0..1 sudah dihaluskan."""
    cam = bpy.data.cameras.new("k"); cam.lens = lensa; cam.clip_end = 1000; ko = bpy.data.objects.new("k", cam); sc.collection.objects.link(ko); sc.camera = ko
    sasaran = Vector(sasaran)
    for f in range(1, N + 1):
        u = (f - 1) / (N - 1); u = u * u * (3 - 2 * u) * .5 + u * .5
        az, el, jr = jalur(u)
        ko.location = sasaran + arah(az, el) * jr; ko.rotation_euler = (ko.location - sasaran).to_track_quat("Z", "Y").to_euler()
        ko.keyframe_insert("location", frame=f); ko.keyframe_insert("rotation_euler", frame=f)

def render(sc):
    sc.render.engine = "BLENDER_EEVEE"; sc.render.fps = 30; sc.frame_start, sc.frame_end = 1, N
    sc.eevee.taa_render_samples = 32; sc.eevee.use_shadows = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"
    if MODE == "still":
        sc.render.resolution_x, sc.render.resolution_y = 1280, 720
        for f in map(int, SISA[0].split(",")):
            sc.frame_set(f); sc.render.filepath = os.path.join(KELUAR, f"s{f:04d}.png"); bpy.ops.render.render(write_still=True)
    else:
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
        sc.render.filepath = os.path.join(KELUAR, "f"); bpy.ops.render.render(animation=True)
