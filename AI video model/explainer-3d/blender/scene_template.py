# explainer-3d scene template. Runs inside Blender (4.2 or newer, tested on 5.2), headless:
#
#   blender -b --factory-startup -P blender/scene_template.py -- --job <job folder> [options]
#
# Options: --scale 50 (percent of 1080x1920)  --shots all|s1,s4  --frames s1:12,s4:170 (only these)
#          --samples 16  --out <folder> (default <job>/frames)  --save-blend <file.blend>  --stats
#
# It reads <job>/scene.json (subject, setting, devices, one entry per shot) and <job>/plan.json (frame
# ranges from plan.py). Change the objects in scene.json; the cameras, lights, ground and render
# settings below stay the same for every Short. Every shot gets its own moving camera, keyed on every
# frame, so the camera never sits still. Frames go to <out>/<shot>/f0000.jpg with a few handle frames
# either side so compose.py can dissolve between shots.
import json
import math
import os
import random
import sys

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
try:
    import bpy
    import bmesh
    from mathutils import Euler, Vector
except ImportError:
    print(open(__file__, encoding="utf-8").read().split("import json")[0].replace("# ", "").replace("#", ""))
    raise SystemExit(0 if any(a in ("-h", "--help") for a in ARGS) else 2)


def arg(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1] if i + 1 < len(ARGS) and not ARGS[i + 1].startswith("--") else True
    return default


JOB = arg("--job")
if not JOB:
    raise SystemExit("--job <folder> is required")
SCALE = int(arg("--scale", 50))
SHOTS = arg("--shots", "all")
ONLY = arg("--frames")
SAMPLES = int(arg("--samples", 16))
OUT = arg("--out") or os.path.join(JOB, "frames")
SAVE = arg("--save-blend")
STATS = bool(arg("--stats", False))

SC = json.load(open(os.path.join(JOB, "scene.json"), encoding="utf-8"))
PLAN = json.load(open(os.path.join(JOB, "plan.json"), encoding="utf-8"))
N = PLAN["frames"]
FPS = PLAN.get("fps", 30)
HANDLE = PLAN.get("dissolve", 5) // 2 + 2
random.seed(SC.get("seed", 11))
S = bpy.context.scene
PREF = bpy.context.preferences.edit
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)


# ---------------------------------------------------------------- colour and easing helpers
def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h, mul=1.0):
    h = h.lstrip("#")
    return tuple(min(1.0, lin(int(h[i:i + 2], 16)) * mul) for i in (0, 2, 4)) + (1.0,)


def sine_io(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def p2_io(t):
    t = max(0.0, min(1.0, t))
    return 2 * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2


def expo_out(t):
    t = max(0.0, min(1.0, t))
    return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)


def back_out(t, s=3.0):
    t = max(0.0, min(1.0, t)) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def direction(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


GROUND = SC.get("ground", "#3CADC1")
ALERT = SC.get("alert", "#FF7A1A")
GOLD = "#FFC233"


# ---------------------------------------------------------------- object helpers
def key(o, path, f, value, interp="LINEAR"):
    PREF.keyframe_new_interpolation_type = interp
    setattr(o, path, value)
    o.keyframe_insert(path, frame=f)


def link(o):
    S.collection.objects.link(o)
    return o


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True


def socket(node, name, kind=None):
    for s in node.inputs:
        if s.name == name and (kind is None or s.type == kind):
            return s
    return node.inputs[name]


def mat(name, color, rough=0.35, metal=0.0, coat=0.0, sss=0.0, emis=None, estr=0.0, alpha=1.0, sssr=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.06
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Alpha"].default_value = alpha
    if sssr:
        b.inputs["Subsurface Radius"].default_value = sssr
    if emis:
        b.inputs["Emission Color"].default_value = emis
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


def bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


def mottle(m, c1, c2, scale=1.6):
    """Low-frequency colour variation so a flat colour reads as a material, not plastic."""
    nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 6.0
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    socket(mx, "A", "RGBA").default_value = c1
    socket(mx, "B", "RGBA").default_value = c2
    nt.links.new(n.outputs["Fac"], socket(mx, "Factor", "VALUE"))
    out = [s for s in mx.outputs if s.type == "RGBA"][0]
    nt.links.new(out, bsdf(m).inputs["Base Color"])


def prim(kind, name, loc=(0, 0, 0), m=None, **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, **kw)
    o = bpy.context.object
    o.name = name
    if kind not in ("cube", "plane"):
        smooth(o)
    if m:
        o.data.materials.append(m)
    return o


def _empty(e, loc):
    e.location = loc
    return link(e)


def area(name, loc, aim, energy, size, color=(1, 1, 1)):
    l = link(bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")))
    l.location = loc
    l.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    l.data.energy = energy
    l.data.size = size
    l.data.shape = "DISK"
    l.data.color = color
    return l


def point(name, loc, color, energy=0.0, soft=0.2):
    l = link(bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")))
    l.location = loc
    l.data.color = color
    l.data.energy = energy
    l.data.shadow_soft_size = soft
    return l


GROUPS = {}


def grp(name, *objs):
    GROUPS.setdefault(name, []).extend(objs)


def bbox(objs):
    bpy.context.view_layer.update()
    pts = []
    for o in objs:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


# ---------------------------------------------------------------- setting: teal studio ground or a chamber
SET = SC.get("setting", "studio")
G = hexc(GROUND)
w = bpy.data.worlds.new("world")
S.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = hexc(GROUND, 0.9)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

M_floor = mat("ground", G, rough=0.55)
nt = M_floor.node_tree
tc = nt.nodes.new("ShaderNodeTexCoord")
ln = nt.nodes.new("ShaderNodeVectorMath")
ln.operation = "LENGTH"
nt.links.new(tc.outputs["Object"], ln.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = 0.0
mr.inputs["From Max"].default_value = 0.12
mr.inputs["To Min"].default_value = 0.42
mr.inputs["To Max"].default_value = 0.12
nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
bsdf(M_floor).inputs["Emission Color"].default_value = G
nt.links.new(mr.outputs["Result"], bsdf(M_floor).inputs["Emission Strength"])
floor = prim("plane", "ground", (0, 0, 0), M_floor, size=1)
floor.scale = (200, 200, 1)
grp("studio", floor)

PLATE_Z = 0.0
if SET == "chamber":
    PLATE_Z = 0.45
    # one-sided walls facing inward: a camera outside the box sees straight through them (a cutaway set)
    M_wall = mat("wall", hexc(GROUND, 0.55), rough=0.4, coat=0.2)
    M_panel = mat("panel", hexc("#C9A36A"), rough=0.45)
    for m_ in (M_wall, M_panel):
        for attr in ("use_backface_culling", "use_backface_culling_shadow"):
            try:
                setattr(m_, attr, True)
            except Exception:
                pass
    M_plate = mat("plate", hexc(GROUND, 1.3), rough=0.65)
    h90 = math.pi / 2
    walls = []
    for n, loc, rot, sc in (("left", (-4.0, 0, 2.5), (0, h90, 0), (5, 7, 1)),
                            ("right", (4.0, 0, 2.5), (0, -h90, 0), (5, 7, 1)),
                            ("back", (0, 3.5, 2.5), (h90, 0, 0), (8, 5, 1)),
                            ("floor", (0, 0, 0.002), (0, 0, 0), (8, 7, 1)),
                            ("ceil", (0, 0, 5.0), (math.pi, 0, 0), (8, 7, 1)),
                            ("panel", (3.98, 0.4, 3.2), (0, -h90, 0), (2.0, 2.8, 1))):
        o = prim("plane", "c_" + n, loc, M_panel if n == "panel" else M_wall, size=1, rotation=rot)
        o.scale = sc
        walls.append(o)
    panel = walls.pop()
    plate = prim("cylinder", "plate", (0, 0, 0.3), M_plate, vertices=96, radius=2.8, depth=0.12)
    lamp = area("chamber_top", (0, -0.8, 4.9), (0, 0, 0), 260, 5, (1.0, 0.96, 0.88))
    grp("chamber", *walls, panel, plate, lamp)
    PLATE_Z = 0.36


# ---------------------------------------------------------------- the subject
SUB = SC.get("subject", {"kind": "sphere"})
KIND = SUB.get("kind", "sphere")
C1 = hexc(SUB.get("color", "#6A2C8C"))
C2 = hexc(SUB.get("inner_color", "#9CCB4A"))
M_sub = mat("subject", C1, rough=SUB.get("roughness", 0.22), coat=SUB.get("coat", 0.7), sss=0.25,
            sssr=(0.7, 1.0, 0.3))
mottle(M_sub, C1, hexc(SUB.get("color", "#6A2C8C"), 1.35))
M_in = mat("inner", C2, rough=0.3, coat=0.35, sss=0.4, sssr=(0.7, 1.0, 0.3))
mottle(M_in, C2, hexc(SUB.get("inner_color", "#9CCB4A"), 0.7), 9.0)
subject = []
HOT = None

if KIND == "split-sphere":
    # one oval fruit or ball cut almost in half and opened in a V, joined at a hinge (the grape example)
    TH = math.radians(SUB.get("open_degrees", 54))

    def half(sg, ms, mi):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=72, ring_count=36, radius=1.0, rotation=(0, math.pi / 2, 0))
        o = bpy.context.object
        bpy.ops.object.transform_apply(rotation=True)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0),
                               plane_no=(1, 0, 0), clear_inner=True)
        res = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
        for f in res["faces"]:
            f.material_index = 1
        for v in bm.verts:
            v.co = Vector((sg * v.co.x * 1.15, v.co.y * 0.85, v.co.z * 0.85 + 0.85))
        if sg < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.normal_update()
        bm.to_mesh(o.data)
        bm.free()
        for p in o.data.polygons:
            p.use_smooth = p.material_index == 0
        o.data.materials.append(ms)
        o.data.materials.append(mi)
        o.rotation_euler = (0, sg * TH, 0)
        return o
    hz = PLATE_Z + 0.58
    for sg in (1, -1):
        h = half(sg, M_sub, M_in)
        h.name = f"half_{'R' if sg > 0 else 'L'}"
        h.location = (0, 0, hz)
        subject.append(h)
        if SUB.get("seeds", True):
            for sy in (-0.24, 0.22):
                sd = prim("uv_sphere", "seed", (0, 0, 0), mat("seed", hexc("#5A3A12"), rough=0.3, coat=0.6),
                          segments=16, ring_count=8, radius=1.0)
                sd.scale = (0.035, 0.07, 0.15)
                sd.parent = h
                sd.location = (sg * 0.0, sy, 0.95)
                subject.append(sd)
    hinge = prim("uv_sphere", "hinge", (0, 0, hz), M_sub, segments=24, ring_count=12, radius=1.0)
    hinge.scale = (0.1, 0.32, 0.07)
    subject.append(hinge)
    HOT = Vector((0, 0, hz + 0.14))
elif KIND == "glb":
    path = SUB["path"]
    if not os.path.isabs(path):
        path = os.path.join(JOB, path)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = _empty(bpy.data.objects.new("subject_root", None), (0, 0, 0))
    for o in new:
        if o.parent is None:
            o.parent = root
    lo, hi = bbox(new)
    s = SUB.get("size", 2.4) / max(hi - lo)
    root.scale = (s, s, s)
    root.rotation_euler = (0, 0, math.radians(SUB.get("turn", 0)))
    bpy.context.view_layer.update()
    lo, hi = bbox(new)
    root.location = (-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, PLATE_Z - lo.z)
    subject = [o for o in new if o.type == "MESH"]
else:
    size = SUB.get("size", 2.0)
    if KIND == "box":
        o = prim("cube", "subject", (0, 0, 0), M_sub)
        o.scale = (size * 0.5, size * 0.5, size * 0.5)
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = 0.08 * size
        bv.segments = 4
        smooth(o)
    elif KIND == "cylinder":
        o = prim("cylinder", "subject", (0, 0, 0), M_sub, vertices=96, radius=size * 0.4, depth=size)
    elif KIND == "capsule":
        o = prim("uv_sphere", "subject", (0, 0, 0), M_sub, segments=64, ring_count=32, radius=size * 0.35)
        o.scale = (1, 1, 1.45)
    else:
        o = prim("uv_sphere", "subject", (0, 0, 0), M_sub, segments=64, ring_count=32, radius=size * 0.5)
    lo, hi = bbox([o])
    o.location.z = PLATE_Z - lo.z
    subject = [o]

LO, HI = bbox(subject)
CEN = (LO + HI) / 2
HH = max((HI - LO).z, (HI - LO).x * 0.8) / 2
if HOT is None:
    hs = SC.get("hotspot", [0, 0, 1])
    HOT = Vector((CEN.x + hs[0] * (HI.x - LO.x) / 2, CEN.y + hs[1] * (HI.y - LO.y) / 2, CEN.z + hs[2] * (HI.z - LO.z) / 2))
grp("subject", *subject)


# ---------------------------------------------------------------- which frames each device is seen in
SHOT_SPECS = SC["shots"]
CUTS = PLAN["shots"]


def window(dev):
    fr = set()
    for spec, cut in zip(SHOT_SPECS, CUTS):
        if dev in spec.get("show", []):
            fr.update(range(max(0, cut["start"] - HANDLE - 1), min(N, cut["end"] + HANDLE + 1)))
    return sorted(fr)


def first_frame(dev):
    for spec, cut in zip(SHOT_SPECS, CUTS):
        if dev in spec.get("show", []):
            return cut["start"]
    return 0


DEV = SC.get("devices", {})
M_gold = mat("gold", hexc(GOLD), rough=0.3, emis=hexc(GOLD), estr=4.0)
M_alert = mat("alert", hexc(ALERT), emis=hexc(ALERT), estr=9.0)

# glow: the hot spot, the "active" thing, in the one alert colour
FR = window("glow")
if FR:
    g = prim("uv_sphere", "glow", tuple(HOT), M_alert, segments=24, ring_count=12, radius=0.14)
    gl = point("glow_light", HOT + Vector((0, 0, 0.3)), hexc(ALERT)[:3])
    f0, f1 = FR[0], FR[-1]
    for f in FR:
        t = (f - f0) / max(1, f1 - f0)
        pulse = 1 + 0.12 * math.sin(f * 0.5)
        key(g, "scale", f, (lerp(0.35, 1.0, sine_io(t)) * pulse,) * 3)
        key(gl.data, "energy", f, lerp(8, 60, sine_io(t)) * pulse)
    grp("glow", g, gl)

# arcs: flickering electric arcs across the hot spot
FR = window("arcs")
if FR:
    M_arc = mat("arc", (1, 1, 1, 1), emis=(0.75, 0.65, 1.0, 1), estr=8.0)
    arcs = []
    for i in range(8):
        cu = bpy.data.curves.new("arc", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.008 * HH
        sp = cu.splines.new("POLY")
        sp.points.add(8)
        a = HOT + Vector((-random.uniform(0.2, 0.6), random.uniform(-0.3, 0.3), 0.05)) * HH
        b = HOT + Vector((random.uniform(0.2, 0.6), random.uniform(-0.3, 0.3), 0.05)) * HH
        for k in range(9):
            t = k / 8
            p = a.lerp(b, t) + Vector((0, 0, math.sin(t * math.pi) * random.uniform(0.1, 0.35) * HH))
            if 0 < k < 8:
                p += Vector([random.uniform(-0.06, 0.06) * HH for _ in range(3)])
            sp.points[k].co = (*p, 1)
        o = link(bpy.data.objects.new("arc", cu))
        o.data.materials.append(M_arc)
        arcs.append(o)
    al = point("arc_light", HOT + Vector((0, 0, 0.3)), (0.75, 0.6, 1.0))
    for f in FR[::2]:
        on = [x for x in arcs if random.random() < 0.3] or [random.choice(arcs)]
        for x in arcs:
            key(x, "scale", f, (1, 1, 1) if x in on else (0.001,) * 3, "CONSTANT")
        key(al.data, "energy", f, 6 + 5 * len(on), "CONSTANT")
    grp("arcs", *arcs, al)

# flame: a glowing gas volume with no hard outline (plasma or fire), rising when a shot asks
FR = window("flame")
if FR:
    root = _empty(bpy.data.objects.new("flame_root", None), tuple(HOT))
    pm = bpy.data.materials.new("flame")
    pm.use_nodes = True
    nt = pm.node_tree
    nt.nodes.clear()
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    emv = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.7
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    mk = nt.nodes.new("ShaderNodeMapRange")
    mk.inputs["From Min"].default_value = 0.1
    mk.inputs["From Max"].default_value = 0.98
    mk.inputs["To Min"].default_value = 1.0
    mk.inputs["To Max"].default_value = 0.0
    nt.links.new(ln.outputs["Value"], mk.inputs["Value"])
    nr = nt.nodes.new("ShaderNodeMapRange")
    nr.inputs["From Min"].default_value = 0.42
    nr.inputs["From Max"].default_value = 0.68
    nt.links.new(nz.outputs["Fac"], nr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(mk.outputs["Result"], mul.inputs[0])
    nt.links.new(nr.outputs["Result"], mul.inputs[1])
    core = nt.nodes.new("ShaderNodeMath")
    core.operation = "POWER"
    core.inputs[1].default_value = 5.0
    nt.links.new(mk.outputs["Result"], core.inputs[0])
    dens = nt.nodes.new("ShaderNodeMath")
    dens.operation = "ADD"
    dens.use_clamp = True
    nt.links.new(mul.outputs["Value"], dens.inputs[0])
    nt.links.new(core.outputs["Value"], dens.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    fire = DEV.get("flame", {}).get("colors", "plasma") == "fire"
    stops = ([(0.0, (0.5, 0.05, 0.0)), (0.45, (1.0, 0.25, 0.02)), (0.75, (1.0, 0.6, 0.1)), (1.0, (1.0, 0.95, 0.7))]
             if fire else
             [(0.0, (0.45, 0.03, 0.9)), (0.45, (1.0, 0.2, 0.55)), (0.75, (1.0, 0.6, 0.3)), (1.0, (1.0, 0.93, 0.85))])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = els.new(pos)
        e.color = (*col, 1)
    nt.links.new(dens.outputs["Value"], ramp.inputs["Fac"])
    stg = nt.nodes.new("ShaderNodeMath")
    stg.operation = "MULTIPLY"
    stg.inputs[1].default_value = 1.0
    nt.links.new(dens.outputs["Value"], stg.inputs[0])
    nt.links.new(ramp.outputs["Color"], emv.inputs["Color"])
    nt.links.new(stg.outputs["Value"], emv.inputs["Strength"])
    nt.links.new(emv.outputs["Emission"], outn.inputs["Volume"])
    for f in (0, N + 10):
        mp.inputs["Location"].default_value = (0, 0, -f * 0.05)
        PREF.keyframe_new_interpolation_type = "LINEAR"
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0.75))
    vol = bpy.context.object
    vol.name = "flame_volume"
    vol.scale = (1.0, 1.0, 1.5)
    vol.parent = root
    vol.data.materials.append(pm)
    fl = point("flame_light", (0, 0, 0.8), (1.0, 0.45, 0.6) if not fire else (1.0, 0.5, 0.15), soft=0.6)
    fl.parent = root
    rise = {}
    for spec, cut in zip(SHOT_SPECS, CUTS):
        if "flame" in spec.get("show", []) and spec.get("move") == "rise":
            rise[cut["name"]] = (cut["start"], cut["end"])
    f0 = FR[0]
    for f in FR:
        grow = back_out((f - f0) / 9.0) if f - f0 < 9 else 1.0
        up = 0.0
        for a_, b_ in rise.values():
            if f >= a_:
                up = max(up, sine_io((f - a_) / max(1, b_ - a_)) * 2.2 * HH)
        sc = HH * 0.75 * (0.15 + 0.85 * grow) * (1 + 0.06 * math.sin(f * 0.7))
        key(root, "scale", f, (sc,) * 3)
        key(root, "location", f, tuple(HOT + Vector((0, 0, 0.05 + up))))
        key(fl.data, "energy", f, (35 + 25 * random.random()) * (0.3 + 0.7 * grow))
    grp("flame", vol, fl)

# rings: a train of gold rings travelling from a source into the hot spot (waves, signals, energy in)
FR = window("rings")
if FR:
    cfg = DEV.get("rings", {})
    src = HOT + direction(*cfg.get("from", [70, 30])) * 3.6 * HH
    axis = (HOT - src).normalized()
    rot = axis.to_track_quat("Z", "Y").to_euler()
    rings = []
    for i in range(6):
        bpy.ops.mesh.primitive_torus_add(location=tuple(src), rotation=rot, major_radius=0.55 * HH,
                                         minor_radius=0.03 * HH, major_segments=64, minor_segments=10)
        t = bpy.context.object
        smooth(t)
        t.data.materials.append(M_gold)
        for f in FR:
            u = ((f + i * 8) % 48) / 48.0
            s = min(1.0, u * 6) * (1 - expo_out(max(0.0, (u - 0.85) / 0.15)) * 0.9)
            key(t, "location", f, tuple(src.lerp(HOT, u)))
            key(t, "scale", f, (max(0.02, s),) * 3)
        rings.append(t)
    grp("rings", *rings)

# beads: glowing beads running over the surface into the hot spot (flow, current, heat gathering)
FR = window("beads")
if FR:
    half_ext = (HI - LO) / 2 * 1.06
    beads = []
    for i in range(12):
        az = random.uniform(0, 2 * math.pi)
        el = random.uniform(-0.2, 1.2)
        start = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        hd = (HOT - CEN)
        hd = Vector((hd.x / max(half_ext.x, 1e-3), hd.y / max(half_ext.y, 1e-3), hd.z / max(half_ext.z, 1e-3))).normalized()
        b = prim("uv_sphere", "bead", (0, 0, 0), M_alert, segments=12, ring_count=6, radius=0.045 * HH)
        ph = random.randint(0, 29)
        for f in FR:
            u = ((f + ph) % 30) / 30.0
            d = start.lerp(hd, sine_io(u)).normalized()
            p = CEN + Vector((d.x * half_ext.x, d.y * half_ext.y, d.z * half_ext.z))
            key(b, "location", f, tuple(p))
            key(b, "scale", f, (max(0.02, min(1.0, u * 8, (1 - u) * 8)),) * 3)
        beads.append(b)
    grp("beads", *beads)

# xray: the same subject turned see-through, with the hot spot glowing inside
FR = window("xray")
if FR:
    M_x = mat("xray", hexc("#B8F0FF"), rough=0.05, alpha=0.22, emis=hexc("#9FE8FF"), estr=0.4)
    xs = []
    for o in subject:
        c = o.copy()
        link(c)
        for sl in c.material_slots:
            sl.link = "OBJECT"
            sl.material = M_x
        xs.append(c)
    core_ = prim("uv_sphere", "xray_core", tuple(HOT), M_alert, segments=24, ring_count=12, radius=0.12 * HH)
    xl = point("xray_light", HOT + Vector((0, 0, 0.2)), hexc(ALERT)[:3], 60)
    grp("xray", *xs, core_, xl)

# arrow: a real 3D arrow pointing at the hot spot (information as an object, never an overlay)
FR = window("arrow")
if FR:
    M_ar = mat("arrow", hexc(ALERT), rough=0.25, coat=0.8)
    root = _empty(bpy.data.objects.new("arrow_root", None), tuple(HOT))
    shaft = prim("cylinder", "arrow_shaft", (0, 0, 1.05 * HH), M_ar, vertices=32, radius=0.07 * HH, depth=0.9 * HH)
    head = prim("cone", "arrow_head", (0, 0, 0.42 * HH), M_ar, vertices=32, radius1=0.2 * HH, depth=0.4 * HH,
                rotation=(math.pi, 0, 0))
    for o in (shaft, head):
        o.parent = root
    f0 = first_frame("arrow")
    for f in FR:
        pop = back_out((f - f0) / 7.0) if f >= f0 else 0.0
        key(root, "scale", f, (max(0.001, pop),) * 3)
        key(root, "location", f, tuple(HOT + Vector((0, 0, 0.12 * HH + 0.06 * HH * math.sin(f * 0.25)))))
    grp("arrow", shaft, head)

# atoms: a zoom inside, far away from the main set; electrons orbit, then get thrown off
AO = Vector((0, 300, 0))
FR = window("atoms")
if FR:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=60, location=tuple(AO))
    dome = bpy.context.object
    dm = bpy.data.materials.new("micro_dome")
    dm.use_nodes = True
    nt = dm.node_tree
    nt.nodes.clear()
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = hexc(GROUND, 0.12)
    rp.color_ramp.elements[1].color = hexc(GROUND, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp_ = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp_.inputs["Vector"])
    dv = nt.nodes.new("ShaderNodeMapRange")
    dv.inputs["From Min"].default_value = -60
    dv.inputs["From Max"].default_value = 60
    nt.links.new(sp_.outputs["Y"], dv.inputs["Value"])
    nt.links.new(dv.outputs["Result"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], outn.inputs["Surface"])
    dome.data.materials.append(dm)
    M_a = mat("atom_a", hexc(SUB.get("color", "#6A2C8C"), 1.4), rough=0.15, coat=1.0)
    M_b = mat("atom_b", hexc(ALERT), rough=0.15, coat=1.0)
    M_el = mat("electron", hexc("#55E0FF"), emis=hexc("#55E0FF"), estr=12.0)
    M_orb = mat("orbit", hexc("#55E0FF"), emis=hexc("#55E0FF"), estr=2.0, alpha=0.5)
    parts = [dome]
    rip0 = first_frame("atoms") + 10
    for ai, (p, rad, m, ne) in enumerate([((0, 0, 0), 1.5, M_a, 3), ((3.6, 2.5, 1.6), 1.1, M_b, 2),
                                          ((-3.5, 2.8, -1.4), 1.2, M_a, 2), ((0.8, 4.5, 3.6), 1.0, M_b, 1)]):
        c = AO + Vector(p)
        parts.append(prim("uv_sphere", "atom", tuple(c), m, segments=48, ring_count=24, radius=rad))
        for e_ in range(ne):
            tilt = (random.uniform(0.3, 1.2) * (1 if e_ % 2 else -1), random.uniform(-0.6, 0.6), random.uniform(0, 3))
            orad = rad + 0.55 + e_ * 0.32
            bpy.ops.mesh.primitive_torus_add(location=tuple(c), rotation=tilt, major_radius=orad, minor_radius=0.018,
                                             major_segments=64, minor_segments=8)
            orb = bpy.context.object
            orb.data.materials.append(M_orb)
            el = prim("uv_sphere", "electron", (0, 0, 0), M_el, segments=16, ring_count=8, radius=0.2)
            R = Euler(tilt).to_matrix()
            ph = random.uniform(0, 6.28)
            rip = rip0 + ai * 5 + e_ * 4
            for f in FR:
                if f <= rip:
                    ang = ph + f * 0.36
                    pos = c + R @ Vector((math.cos(ang), math.sin(ang), 0)) * orad
                    key(orb, "scale", f, (1, 1, 1))
                else:
                    ang = ph + rip * 0.36
                    d = R @ Vector((math.cos(ang), math.sin(ang), 0))
                    tg = R @ Vector((-math.sin(ang), math.cos(ang), 0))
                    fly = (d * 0.5 + tg * 0.6 + Vector((0, -0.75, 0.3))).normalized()
                    pos = c + d * orad + fly * 14 * expo_out((f - rip) / 20.0)
                    key(orb, "scale", f, (max(0.001, 1 - (f - rip) / 8.0),) * 3)
                key(el, "location", f, tuple(pos))
            parts += [orb, el]
    k = area("micro_key", tuple(AO + Vector((-6, -9, 8))), tuple(AO), 2600, 9)
    r_ = point("micro_rim", AO + Vector((4, 7, 3)), hexc(ALERT)[:3], 3000, 1.0)
    grp("atoms", *parts, k, r_)


# ---------------------------------------------------------------- lights (scaled to the subject)
D = 3.0 * HH + 3.0
grp("light", area("key", tuple(CEN + Vector((-0.7, -1.0, 0.9)) * D), tuple(CEN), 380 * (D / 6) ** 2, 3.0 * HH,
                  (1.0, 0.96, 0.9)),
    area("fill", tuple(CEN + Vector((1.0, -0.8, 0.3)) * D), tuple(CEN), 120 * (D / 6) ** 2, 4.0 * HH, (0.85, 0.95, 1.0)),
    area("rim", tuple(CEN + Vector((0.3, 1.1, 0.9)) * D), tuple(CEN), 450 * (D / 6) ** 2, 2.5 * HH, (0.8, 0.95, 1.0)),
    area("top", tuple(CEN + Vector((0, 0, 1.3)) * D), tuple(CEN), 150 * (D / 6) ** 2, 5.0 * HH))


# ---------------------------------------------------------------- cameras: one per shot, keyed on every frame
VIEWS = {"front": (0, 12), "front-high": (12, 34), "three-quarter": (35, 22), "side": (90, 10),
         "top": (8, 72), "low": (20, 3), "back": (175, 20), "close-high": (0, 55)}


def cam_for(spec, cut):
    micro = "atoms" in spec.get("show", [])
    lens = spec.get("lens", 40)
    cd = bpy.data.cameras.new(cut["name"])
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36
    cd.clip_start = 0.02
    cd.clip_end = 3000
    c = link(bpy.data.objects.new(cut["name"], cd))
    tgt = _empty(bpy.data.objects.new(cut["name"] + "_aim", None), (0, 0, 0))
    tr = c.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    cd.dof.use_dof = True
    cd.dof.focus_object = tgt
    cd.dof.aperture_fstop = spec.get("fstop", 2.8)
    v = spec.get("view", "front-high")
    az0, el0 = VIEWS[v] if isinstance(v, str) else v
    size0 = spec.get("size", 0.55)
    tname = spec.get("target", "hotspot" if spec.get("move") == "crash" else "subject")
    if micro:
        T0, ext = AO, 3.2
    elif tname == "hotspot":
        T0, ext = HOT, 0.45 * HH
    else:
        T0, ext = CEN, HH
    move = spec.get("move", "push")
    vfov = 2 * math.atan(18.0 / lens)
    a, b = cut["start"], cut["end"]
    f0, f1 = a - HANDLE - 1, b + HANDLE + 1
    cf = cut.get("crash_frame", a + int((b - a) * 0.45))
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0)
        az, el, size, T = az0 + 6 * t, el0, size0, Vector(T0)
        if move == "push":
            size = size0 * lerp(1.0, 1.5, sine_io(t))
        elif move == "pull":
            size = size0 * lerp(1.5, 1.0, sine_io(t))
            az = az0 - 6 * t
        elif move == "orbit":
            az = az0 + 35 * p2_io(t)
            size = size0 * 1.1
        elif move == "drift":
            size = size0 * lerp(1.0, 1.15, t)
        elif move == "whip":
            az = az0 - 55 * (1 - expo_out((f - a) / 10.0)) + 4 * t
            size = size0 * lerp(1.0, 1.2, t)
        elif move == "rise":
            el = el0 + 18 * sine_io(t)
            size = size0 * lerp(1.0, 0.75, sine_io(t))
            T = T + Vector((0, 0, 1.6 * HH * sine_io(t)))
        elif move == "crash":
            if f < cf:
                size = size0 * lerp(1.0, 1.15, (f - f0) / max(1, cf - f0))
                T = Vector(CEN).lerp(HOT, 0.5) if not micro else T
            else:
                u = expo_out((f - cf) / 8.0)
                size = size0 * lerp(1.15, 2.0, u) * (1 + 0.05 * (f - cf - 8) / max(1, f1 - cf) if f > cf + 8 else 1)
                T = Vector(CEN).lerp(HOT, 0.5).lerp(HOT, u) if not micro else T
            ext_ = HH
            d = ext_ / (size * math.tan(vfov / 2))
            key(c, "location", f, tuple(T + direction(az, el) * d))
            key(tgt, "location", f, tuple(T))
            continue
        d = ext / (size * math.tan(vfov / 2))
        key(c, "location", f, tuple(T + direction(az, el) * d))
        key(tgt, "location", f, tuple(T))
    return c


CAMS = {cut["name"]: cam_for(spec, cut) for spec, cut in zip(SHOT_SPECS, CUTS)}


# ---------------------------------------------------------------- render settings
r = S.render
r.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in r.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, SCALE
r.fps = FPS
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 92
ee = S.eevee
ee.taa_render_samples = SAMPLES
for attr, val in (("use_raytracing", True), ("ray_tracing_method", "SCREEN"), ("use_shadows", True),
                  ("use_fast_gi", True), ("volumetric_tile_size", "4"), ("volumetric_samples", 64),
                  ("volumetric_end", 80)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
S.view_settings.view_transform = "Standard"
S.view_settings.look = "None"
try:
    g = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers")
    gl_ = g.nodes.new("CompositorNodeGlare")
    go = g.nodes.new("NodeGroupOutput")
    gl_.inputs["Type"].default_value = "Bloom"
    gl_.inputs["Threshold"].default_value = 2.5
    gl_.inputs["Strength"].default_value = 0.18
    gl_.inputs["Size"].default_value = 0.45
    g.links.new(rl.outputs["Image"], gl_.inputs["Image"])
    g.links.new(gl_.outputs["Image"], go.inputs[0])
    S.compositing_node_group = g
    r.use_compositing = True
except Exception as e:  # older Blender: no bloom, everything else still works
    print("NOTE no bloom on this Blender version:", e)

if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
    print("SAVED", SAVE, flush=True)

# ---------------------------------------------------------------- render
only = {}
if ONLY and ONLY is not True:
    for item in ONLY.split(","):
        n_, f_ = item.split(":")
        only.setdefault(n_, []).append(int(f_))
spec_by = {cut["name"]: spec for spec, cut in zip(SHOT_SPECS, CUTS)}
for cut in CUTS:
    name = cut["name"]
    if only and name not in only:
        continue
    if not only and SHOTS != "all" and name not in SHOTS.split(","):
        continue
    spec = spec_by[name]
    show = set(spec.get("show", []))
    micro = "atoms" in show
    vis = {"light"} | ({"atoms"} if micro else ({SET} | {"subject"} | show))
    if SET == "chamber" and not micro:
        vis.add("studio")
    if "xray" in show:
        vis.discard("subject")
    for gname, objs in GROUPS.items():
        for o in objs:
            o.hide_render = gname not in vis
    S.camera = CAMS[name]
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    frames = only.get(name) or range(max(0, cut["start"] - HANDLE), min(N, cut["end"] + HANDLE))
    for f in frames:
        S.frame_set(f)
        r.filepath = os.path.join(d, "f%04d.jpg" % f)
        bpy.ops.render.render(write_still=True)
        if STATS:
            im = bpy.data.images.load(r.filepath)
            px = list(im.pixels[:])
            lum = [0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2] for i in range(0, len(px), 4 * 7)]
            mean = sum(lum) / len(lum)
            sd = (sum((x - mean) ** 2 for x in lum) / len(lum)) ** 0.5
            print(f"STATS {name} f{f} mean={mean:.3f} sd={sd:.3f}", flush=True)
            bpy.data.images.remove(im)
    print("DONE", name, flush=True)
print("ALL DONE", flush=True)
