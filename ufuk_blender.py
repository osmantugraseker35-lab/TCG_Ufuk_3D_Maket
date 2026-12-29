# TCG Ufuk - renkli OBJ/GLB, renderlar ve .blend sahnesi
# Once:  python ufuk.py <klasor>      (renksiz_STL ve _katman olusur)
# Sonra: blender --background --factory-startup --python ufuk_blender.py -- <klasor>
# 1 Blender birimi = 1 mm. Pruva +X'e, iskele +Y'ye bakar.
import bpy, math, sys, os, json, glob, shutil
from mathutils import Matrix, Vector

AD = "ufuk"
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__))
LAY = os.path.join(OUT, "_katman")
OBJ_DIR = os.path.join(OUT, "renkli_OBJ"); GLB_DIR = os.path.join(OUT, "renkli_GLB")
for _d in (OBJ_DIR, GLB_DIR):
    os.makedirs(_d, exist_ok=True)
    for _f in os.listdir(_d):
        if _f.lower().endswith((".obj", ".mtl", ".glb")): os.remove(os.path.join(_d, _f))
PLACE = json.load(open(os.path.join(LAY, "yerlesim.json")))
NAMES, STAND = PLACE["names"], PLACE["stand"]
KAYDET = "--hizli" not in sys.argv

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

def mat(name, rgb, metal=0.0, rough=0.6):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1); m.metallic = metal; m.roughness = rough
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m

COLS = {
    "gri": mat("Gri", (0.27, 0.30, 0.33)), "guverte": mat("Guverte", (0.085, 0.09, 0.095), rough=0.9),
    "kirmizi": mat("Su_alti_kirmizi", (0.22, 0.018, 0.012)), "bronz": mat("Pervane_bronz", (0.45, 0.25, 0.07), 0.7, 0.35),
    "beyaz": mat("Beyaz", (0.82, 0.82, 0.80)), "bayrak": mat("Bayrak_kirmizi", (0.62, 0.008, 0.008)),
    "kahve": mat("Kapak_kahve", (0.14, 0.075, 0.03)), "koyu": mat("Koyu", (0.018, 0.020, 0.024)),
    "siyah": mat("Su_hatti_siyah", (0.008, 0.008, 0.009)), "cam": mat("Cam", (0.008, 0.014, 0.026), 0.4, 0.08),
    "kubbe": mat("Kubbe_acik_gri", (0.52, 0.54, 0.55)),
    "stand": mat("Stand_antrasit", (0.028, 0.030, 0.034)), "yazi": mat("Stand_yazi", (0.82, 0.82, 0.80)),
}

def yol_temizle(dosya):
    """.blend icinde kalan kisisel klasor yolunu sil"""
    import re
    try:
        from compression import zstd
        ac, sik = zstd.decompress, zstd.compress
    except ImportError:
        import zstandard
        ac = lambda b: zstandard.ZstdDecompressor().stream_reader(b, read_across_frames=True).read()
        sik = zstandard.ZstdCompressor().compress
    b = open(dosya, "rb").read()
    if b[:4] == bytes.fromhex("28b52ffd"):
        b = ac(b)
    b = re.sub(rb"[A-Z]:\\Users\\[^\x00]*", lambda m: b"//".ljust(len(m.group()), b"\x00"), b)
    open(dosya, "wb").write(sik(b))

def load(path, name, m):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.name = name; o.data.name = name
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = False
    return o

PARTS = {}
for pn in NAMES + [STAND]:
    PARTS[pn] = []
    for f in sorted(glob.glob(os.path.join(LAY, pn + "__*.stl"))):
        c = os.path.basename(f)[len(pn) + 2:-4]
        o = load(f, f"{pn}_{c}", COLS[c.rstrip("0123456789")])
        PARTS[pn].append(o)
SHIP = [o for n in NAMES for o in PARTS[n]]

def export(fname, objs):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=os.path.join(OBJ_DIR, fname + ".obj"), export_selected_objects=True, export_materials=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB_DIR, fname + ".glb"), export_format='GLB', use_selection=True)

if KAYDET:
    export(f"0_{AD}_tamami", SHIP)
    for pn, objs in PARTS.items(): export(pn, objs)
    print("OBJ_GLB_OK")

# ---------------- render ----------------
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.62, 0.68, 0.74, 1); bg.inputs["Strength"].default_value = 0.8
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
for nm, rot, en in (("Gunes", (math.radians(42), math.radians(15), math.radians(-30)), 2.5),
                    ("Dolgu", (math.radians(65), 0, math.radians(150)), 0.9)):
    L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN')); L.data.energy = en
    L.rotation_euler = rot; sc.collection.objects.link(L)
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_start, cam.data.clip_end = 1, 20000

def shot(fname, loc, target, lens=85, ortho=None, res=(1800, 1100)):
    sc.render.resolution_x, sc.render.resolution_y = res
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else: cam.data.type = 'PERSP'; cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, fname); bpy.ops.render.render(write_still=True)

def show(names, stand=False):
    for n, objs in PARTS.items():
        for o in objs: o.hide_render = not (n in names or (stand and n == STAND))

# X = 87.5 - u
show(NAMES)
shot("render_yan.png", (0, -900, 26), (0, 0, 26), ortho=186, res=(2400, 1100))             # sancak
shot("render_iskele.png", (0, 900, 26), (0, 0, 26), ortho=186, res=(2400, 1100))
shot("render_on.png", (900, 0, 28), (0, 0, 28), ortho=80, res=(1100, 1200))
shot("render_arka.png", (-900, 0, 28), (0, 0, 28), ortho=80, res=(1100, 1200))
shot("render_ust.png", (0, 0, 900), (0, 0, 0), ortho=186, res=(2400, 480))
shot("render_yakin_ust_yapi.png", (130, -190, 100), (16, 0, 26), lens=100)
shot("render_yakin_kic.png", (-230, 110, 100), (-64, 0, 14), lens=110)
show(NAMES, True)
shot("render_genel.png", (250, -260, 140), (0, 0, 12), lens=80)
shot("render_stand.png", (-260, -250, 90), (0, 0, 6), lens=80)
shot("render_yakin_yazi.png", (59.5, -300, -12), (59.5, 0, -12), ortho=16, res=(1600, 800))
# parcalar ayrik
for n, objs in PARTS.items():
    d = Vector(PLACE["explode"].get(n, (0, 0, -30)))
    for o in objs: o.matrix_world = Matrix.Translation(d)
shot("render_parcalar.png", (240, -300, 190), (0, 0, 20), lens=62, res=(1800, 1300))
for objs in PARTS.values():
    for o in objs: o.matrix_world = Matrix()

# montaj: boyuna kesit, her parca ayri renk
show([])
RENKLER = [(0.55, 0.08, 0.05), (0.05, 0.25, 0.55), (0.55, 0.38, 0.02), (0.06, 0.35, 0.10), (0.35, 0.08, 0.40),
           (0.80, 0.30, 0.02), (0.02, 0.45, 0.45), (0.03, 0.03, 0.035), (0.45, 0.45, 0.45)]
cut = [load(os.path.join(LAY, f"kesit__{n}.stl"), f"kesit_{n}", mat(f"kesit_{n}", c, rough=0.9))
       for n, c in zip(NAMES + [STAND], RENKLER) if os.path.exists(os.path.join(LAY, f"kesit__{n}.stl"))]
shot("render_montaj.png", (0, 900, 24), (0, 0, 24), ortho=186, res=(2400, 1150))
for o in cut: bpy.data.objects.remove(o)
show(NAMES, True)
print("RENDER_OK")

if KAYDET:
    for scr in bpy.data.screens:
        for area in scr.areas:
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.clip_start, sp.clip_end = 1, 20000
                    sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'
                    sp.region_3d.view_distance = 350
    for objs in PARTS.values():
        for o in objs: o.hide_render = False
    sc.render.filepath = "//render.png"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, AD + ".blend"), compress=True)
    if os.path.exists(os.path.join(OUT, AD + ".blend1")): os.remove(os.path.join(OUT, AD + ".blend1"))
    yol_temizle(os.path.join(OUT, AD + ".blend"))
    shutil.rmtree(LAY, ignore_errors=True)
print("BITTI")
