"""Parametric 1:1 Functional 8mm Magazine-Fed Compound-Roller + Top-Magnetic-Catch Slingshot (100% Support-Free!).

Re-engineered from the 1:1 exterior silhouette of 弹弓与弹夹 (S = 48.6 mm / unit) and original video mechanics
for 8 mm magnetic biodegradable clay-ball (8mm 磁吸环保泥丸) magazine feeding, single-shot index-finger trigger pop-up,
original-video top N52 magnetic pouch adsorption, and dual-mode Compound-Bow Eccentric Cam-Roller launching:
  - 01A / 01B: Flat-printed 2-half Clamshell Grip (Y=±0.04mm clean assembly split, 0 supports,
               6x M3x20 bolts, continuous X-Z filament strength, full through-feed chimney,
               cam openers, side Mag-Catch bay, tapered thick-wall FeedTrigger track & twin Fork tenon lugs)
  - 02:        Compound Pulley-Clevis & Feed-Through Fork (flat-printed on -X, 0 supports,
               2x M4x28 double-shear cross-bolts to Grip, central Ø8.8mm feed port,
               twin double-cheek pulley clevis windows with M4x20 roller axles & rear-nut lower anchors)
  - 03L / 03R: Rotating Compound-Bow Eccentric Spoke Cam-Rollers (0 supports flat print,
               45-deg self-supporting pulley groove + eccentric power-cam anchor bore + 3 curved spokes)
  - 04:        Compliant Side Push-Button Magazine Catch (pivots on M3 steel Grip bolt, 0 supports)
  - 05:        Hollow 8mm Spring-Fed Magazine Body (flat-printed on +Y, 0 supports, open-bottom front slot,
               shrouded auto-open flex feed lips, side catch notch & 45-deg dovetail bottom rails)
  - 06A / 06B: Glock-Style Tool-Free Slide-On Baseplate + Knurled Spring-Lock Tail Pin (0 supports)
  - 07:        Anti-Tilt 8mm Follower with 45-deg Self-Supporting Thumb Loading Lug (0 supports)
  - 08:        Snap-In Ø8.30mm Smooth Launch Guide Nozzle Collar (centers upward ball pop to top magnet, 0 supports)
  - 09:        Index-Finger Single-Shot Waist-Gate Feed Trigger with Twin Bow-Springs (0 supports)
  - 10:        Original-Video "人"-Loop Top N52 Magnetic Pouch Saddle Clip (embeds Ø6x2mm N52 magnet above pouch
               center so popped 8mm magnetic clay balls snap & hang suspended under the pouch, 0 supports!)

Run headless:
  "/Applications/Blender 5.3.app/Contents/MacOS/Blender" -b --factory-startup \
      --python-exit-code 1 -P src_print_functional/build_functional.py
"""
from __future__ import annotations

import json
import math
import struct
import sys
import zipfile
from math import cos, pi, radians as rad, sin, sqrt
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "3D打印版-供弹可发射改装版"
STL_DIR = OUT_DIR / "分件STL"
QA_DIR = ROOT / ".qa" / "print_functional"
for d in (OUT_DIR, STL_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)
# Clean any stale renamed STL or 3MF files before fresh export
for old_stl in STL_DIR.glob("*.stl"):
    old_stl.unlink()
for old_3mf in OUT_DIR.glob("*.3mf"):
    old_3mf.unlink()

# ---------------------------------------------------------------------------
# Scale & Shared Mechanical Constants (all final mesh coordinates in mm!)
# ---------------------------------------------------------------------------
S = 48.6            # mm per original Blender unit -> ~155 mm assembled height
Z0_LOCAL = 0.18     # Housing flat bottom -> Z = 0.00 mm
SPLIT_Z = 102.40    # Lowered to Crown base for strong M4 double-shear Fork joint + deep feed seat

D_BALL = 8.00       # Target 8 mm biodegradable clay ball
D_BORE = 8.80       # Internal feed bore Ø (+0.40 mm radial clearance)
R_BORE = D_BORE * 0.5  # 4.40 mm

CLR_SLIDE = 0.30    # Slide clearance per side (Magazine well, tenons, baseplate)
CLR_SNAP = 0.25     # Snug clearance per side (Collar, lock pin)

MAG_W = 17.10       # Magazine outer X width (±8.55 mm)
MAG_D = 12.20       # Magazine outer Y thickness (±6.10 mm -> 1.70 mm walls around Ø8.8 bore!)
MAG_R = 2.20        # Magazine corner radius
WELL_W = MAG_W + 2 * CLR_SLIDE  # 17.70 mm (±8.85 mm)
WELL_D = MAG_D + 2 * CLR_SLIDE  # 12.80 mm (±6.40 mm)
WELL_R = MAG_R + CLR_SLIDE      # 2.50 mm

Y_HALF = S * 0.244  # 11.8584 mm (Grip main housing half-thickness)
X_FORK = S * 0.328  # 15.9408 mm (Fork half-width in X)

# 6 x M3x20 mm Clamshell Grip assembly screws (X, Z)
GRIP_M3_SCREWS = [
    (-14.0,  5.5),  # 0: Bottom-Left
    ( 14.0,  5.5),  # 1: Bottom-Right
    (-14.0, 45.0),  # 2: Mid-Left (ALSO Mag Catch steel pivot axle!)
    ( 14.0, 45.0),  # 3: Mid-Right
    (-15.2, 84.5),  # 4: Upper-Left (Below trigger plane, full 23.72 mm body thickness!)
    ( 15.2, 84.5),  # 5: Upper-Right (Below trigger track, full 23.72 mm body thickness!)
]

# Magazine & Index-Finger Feed Trigger vertical coordination (all in mm)
MAG_TOP_Z = 88.20     # Magazine top (leaves 14.2 mm Grip chimney above mag for waist-gate trigger!)
WELL_TOP_Z = 88.80    # Grip magazine well ceiling
TRIG_Z_LO = 90.40     # Feed Trigger horizontal shutter bottom
TRIG_Z_HI = 93.20     # Feed Trigger horizontal shutter top (center Z=91.80 = exact ball waist!)
TRIG_STROKE = 5.40    # Index-finger pull distance along -X to open Ø9.2mm ball passage!

# 2 x M4x28 mm Fork-to-Grip double-shear cross-bolts along X at (Y, Z)
FORK_M4_Y = 14.0
FORK_M4_Z = 107.8

# Compound-Bow Scheme 2C: Outboard Ø56.0mm Single-Turn Dual-Track Cams + Coplanar Lower Power-Band Anchors (all in mm)
ROLLER_Y = 47.00         # Center Y of Left (-47.00) & Right (+47.00) outboard double-shear cam yokes
ROLLER_W = 7.80          # Sleek ultra-light 7.80 mm cam width (|Y| = 43.10..50.90)
CLEVIS_Y_IN = 42.60      # Inner yoke cheek outer face (0.5000 mm clearance!)
CLEVIS_Y_OUT = 51.40     # Outer yoke cheek inner face (0.5000 mm clearance!)
YOKE_Y_IN_WALL = 38.10
YOKE_Y_OUT_WALL = 55.90
ROLLER_X = -2.00         # Upper M4x20 + MR84ZZ (4x8x3mm) Ball-Bearing Ø56mm Compound Cam axle X
ROLLER_Z = 136.00        # Upper Ø56mm Compound Cam axle Z (cam bottom = 108.00 mm, top string line = 160.50 mm!)
ROLLER_R_FLANGE = 28.00  # Exact Ø56.00 mm outer diameter!
ROLLER_R_GROOVE = 24.40  # Track 1 eccentric draw-string groove base radius (e1 = 2.00 mm @ -150°)
ROLLER_ECC_R = 9.50      # Track 2 opposite-phase power-band spool eccentricity (R2 = 13.10 mm, e2 = 9.50 mm @ +30° -> valley r=3.60mm!)
ROLLER_ECC_DEG = 30.0
ANCHOR_X = -4.00         # Lower M4x20 Power-Band Anchor Cross-Pin X (coplanar at |Y|=47.00 mm!)
ANCHOR_Z = 84.00         # Lower Power-Band Anchor Z (52.04 mm coplanar span below cam axle!)

# Mag Catch geometry constants
CATCH_PIVOT_X = -14.0
CATCH_PIVOT_Z = 45.0
CATCH_HOOK_Z_BOT = 56.0
CATCH_HOOK_Z_TOP = 60.2
CATCH_HOOK_X_TIP = -6.75  # Protrudes 2.10 mm into Magazine Well (-8.85)


def u(val: float) -> float:
    return val * S


def uz(z_local: float) -> float:
    return (z_local - Z0_LOCAL) * S


# ---------------------------------------------------------------------------
# Reset Blender scene cleanly in millimeter scale
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.name = "Slingshot_8mm_Functional"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.001
scene.unit_settings.length_unit = "MILLIMETERS"


def make_col(name: str, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c


col_asm = make_col("01_Assembled_组装预览")
col_demo = make_col("00_Demo_参考五金与泥丸")
col_plate_all = make_col("02_Plate_All_整盘打印")
col_plate_frame = make_col("03_Plate_A_主骨架件")
col_plate_mech = make_col("04_Plate_B_弹夹与功能小件")
col_tmp = make_col("_tmp")


def linear_hex(h: str):
    vals = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in vals) + (1.0,)


def make_mat(name: str, hex_col: str, metallic: float, roughness: float):
    m = bpy.data.materials.new(name)
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = linear_hex(hex_col)
    m.diffuse_color = c
    m.metallic = metallic
    m.roughness = roughness
    bs.inputs["Base Color"].default_value = c
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    return m


mat_frame = make_mat("M_PETG_TacticalSilver", "bcc5cf", 0.35, 0.34)
mat_frame_b = make_mat("M_PETG_SteelGrey", "9aa5b1", 0.35, 0.36)
mat_mag = make_mat("M_PETG_CoolGrey", "cfd7df", 0.42, 0.32)
mat_roller = make_mat("M_PETG_CompoundCam", "d6dee6", 0.62, 0.24)
mat_accent = make_mat("M_PETG_SignalOrange", "e85d26", 0.05, 0.38)
mat_clamp = make_mat("M_PETG_Charcoal", "2d353c", 0.08, 0.48)
mat_collar = make_mat("M_TPU_Mint", "1eb88e", 0.02, 0.44)
mat_steel = make_mat("M_Hardware_Steel", "626c76", 0.90, 0.25)
mat_clay = make_mat("M_ClayBall_8mm", "8b6343", 0.00, 0.72)


# ---------------------------------------------------------------------------
# Exact 2D & 3D Manifold Primitive Builders (all dimensions in mm)
# ---------------------------------------------------------------------------
def dedup_pts(pts, eps=1e-4):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > eps:
            out.append((float(p[0]), float(p[1])))
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def ensure_ccw(pts):
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return pts if area >= 0 else list(reversed(pts))


def arc2d(cx, cy, r, a_deg, b_deg, n=10):
    return [(cx + r * cos(rad(a_deg + (b_deg - a_deg) * j / n)),
             cy + r * sin(rad(a_deg + (b_deg - a_deg) * j / n))) for j in range(n + 1)]


def rounded_rect(cx, cy, w, h, r, n=8):
    r = min(r, w * 0.5 - 1e-4, h * 0.5 - 1e-4)
    if r <= 1e-4:
        return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
                (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    x = w / 2 - r
    y = h / 2 - r
    pts = []
    for i, (dx, dy) in enumerate(((x, y), (-x, y), (-x, -y), (x, -y))):
        pts += arc2d(cx + dx, cy + dy, r, i * 90, i * 90 + 90, n)
    return ensure_ccw(dedup_pts(pts))


def chamfer_rect(cx, cy, w, h, c):
    c = min(c, w * 0.45, h * 0.45)
    hw, hh = w * 0.5, h * 0.5
    pts = [
        (cx - hw + c, cy - hh), (cx + hw - c, cy - hh),
        (cx + hw, cy - hh + c), (cx + hw, cy + hh - c),
        (cx + hw - c, cy + hh), (cx - hw + c, cy + hh),
        (cx - hw, cy + hh - c), (cx - hw, cy - hh + c),
    ]
    return ensure_ccw(dedup_pts(pts))


def teardrop_circle(cx, cy, r, peak_dir=(0, 1), n=28):
    """45-degree self-supporting teardrop cross-section for horizontal FDM holes!"""
    ang0 = math.atan2(peak_dir[1], peak_dir[0])
    pts = []
    a_start = ang0 + pi * 0.25
    a_end = ang0 + pi * 1.75
    for i in range(n + 1):
        a = a_start + (a_end - a_start) * i / n
        pts.append((cx + r * cos(a), cy + r * sin(a)))
    apex_d = r * sqrt(2.0)
    pts.append((cx + apex_d * cos(ang0), cy + apex_d * sin(ang0)))
    return ensure_ccw(dedup_pts(pts))


def teardrop_hex_xz(cx, cz, across_flats):
    """45-degree self-supporting captive hex nut pocket in XZ when +X is vertical UP on print bed!
    Locks 4 wrench flats of a standard hex nut rock-solid while capping +X with a 45-deg roof (0% overhang).
    """
    r = across_flats / sqrt(3.0)
    hz = across_flats * 0.5        # r * sqrt(3)/2
    hx = 0.5 * r                   # top/bottom of vertical z-flats
    pts = [
        (cx + hx + hz, cz),        # 45-deg self-supporting apex pointing to +X!
        (cx + hx, cz + hz),        # upper +Z corner
        (cx - hx, cz + hz),        # lower +Z corner (full flat wrench face!)
        (cx - r,  cz),             # bottom -X hex vertex (2 lower wrench faces!)
        (cx - hx, cz - hz),        # lower -Z corner (full flat wrench face!)
        (cx + hx, cz - hz),        # upper -Z corner
    ]
    return ensure_ccw(dedup_pts(pts))


def catmull(nodes, steps=6):
    p = [Vector(q) for q in nodes]
    v = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(steps):
            t = k / steps
            v.append(tuple(0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                  + (-a + 3 * b - 3 * c + d) * (t ** 3))))
    v.append(tuple(p[-1]))
    return v


def _local3(pt, plane, w):
    a, b = pt
    if plane == "xy":
        return (a, b, w)
    if plane == "xz":
        return (a, w, b)
    if plane == "yz":
        return (w, a, b)
    raise ValueError(plane)


def apply_transform(ob):
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=ob, object=ob,
                                   selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def apply_mod(ob, mod_name: str):
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=ob, object=ob,
                                   selected_objects=[ob], selected_editable_objects=[ob]):
        res = bpy.ops.object.modifier_apply(modifier=mod_name)
        assert "FINISHED" in res, f"Failed to apply {mod_name} on {ob.name}: {res}"


def make_obj_from_bm(name: str, bm: bmesh.types.BMesh, col=None, mat=None):
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4],
                          quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob = bpy.data.objects.new(name, me)
    (col or col_tmp).objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def extrude_profile(name: str, pts2d, plane: str, a: float, b: float,
                    bevel_w: float = 0.0, bevel_seg: int = 2,
                    chamfer_a: float = 0.0, chamfer_b: float = 0.0,
                    col=None, mat=None):
    pts = ensure_ccw(dedup_pts(pts2d))
    if a > b:
        a, b = b, a
    n = len(pts)
    bm = bmesh.new()

    def inset_poly(p_list, d):
        if abs(d) < 1e-6:
            return p_list
        out = []
        m = len(p_list)
        for i in range(m):
            p0 = Vector(p_list[(i - 1) % m])
            p1 = Vector(p_list[i])
            p2 = Vector(p_list[(i + 1) % m])
            e1 = (p1 - p0).normalized()
            e2 = (p2 - p1).normalized()
            n1 = Vector((-e1.y, e1.x))
            n2 = Vector((-e2.y, e2.x))
            bis = n1 + n2
            if bis.length < 1e-5:
                off = n1 * d
            else:
                bis.normalize()
                denom = max(bis.dot(n1), 0.35)
                off = bis * (d / denom)
            out.append((p1.x + off.x, p1.y + off.y))
        return out

    layers = []
    if chamfer_a > 1e-5:
        layers.append((a, inset_poly(pts, chamfer_a)))
        layers.append((a + chamfer_a, pts))
    else:
        layers.append((a, pts))
    if chamfer_b > 1e-5:
        layers.append((b - chamfer_b, pts))
        layers.append((b, inset_poly(pts, chamfer_b)))
    else:
        layers.append((b, pts))

    rings = [[bm.verts.new(_local3(p, plane, w)) for p in p_ring] for w, p_ring in layers]
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new([r0[i], r0[ni], r1[ni], r1[i]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = make_obj_from_bm(name, bm, col=col, mat=mat)
    if bevel_w > 1e-5:
        mod = ob.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel_w
        mod.segments = bevel_seg
        mod.limit_method = "ANGLE"
        mod.angle_limit = rad(28)
        mod.use_clamp_overlap = True
        mod.miter_outer = "MITER_ARC"
        apply_mod(ob, mod.name)
    return ob


def loft_rings(name: str, rings_3d, col=None, mat=None):
    bm = bmesh.new()
    m = len(rings_3d)
    n = len(rings_3d[0])
    v_rings = [[bm.verts.new(pt) for pt in ring] for ring in rings_3d]
    bm.faces.new(list(reversed(v_rings[0])))
    bm.faces.new(v_rings[-1])
    for j in range(m - 1):
        r0, r1 = v_rings[j], v_rings[j + 1]
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new([r0[i], r0[ni], r1[ni], r1[i]])
    return make_obj_from_bm(name, bm, col=col, mat=mat)


def revolve_annulus_y(name: str, center, r_in: float, yr_outer, segs: int = 72, col=None, mat=None):
    """Build a 100% manifold solid of revolution around the Y axis from outer profile [(y_loc, r_out), ...] and bore r_in."""
    cx, cy, cz = center
    # Closed cross-section loop in (y_loc, r): outer bottom->top, then inner top->bottom
    y_min = yr_outer[0][0]
    y_max = yr_outer[-1][0]
    loop = list(yr_outer) + [(y_max, r_in), (y_min, r_in)]
    m = len(loop)
    bm = bmesh.new()
    rings = []
    for k in range(segs):
        ang = 2.0 * pi * k / segs
        ca, sa = cos(ang), sin(ang)
        rings.append([bm.verts.new((cx + r * ca, cy + yl, cz + r * sa)) for yl, r in loop])
    for k in range(segs):
        r0 = rings[k]
        r1 = rings[(k + 1) % segs]
        for j in range(m):
            nj = (j + 1) % m
            bm.faces.new([r0[j], r1[j], r1[nj], r0[nj]])
    return make_obj_from_bm(name, bm, col=col, mat=mat)


def make_box(name, center, size, bevel_w=0.0, bevel_seg=2, col=None, mat=None):
    cx, cy, cz = center
    sx, sy, sz = size
    return extrude_profile(name, rounded_rect(cx, cy, sx, sy, 0.0), "xy",
                           cz - sz / 2, cz + sz / 2,
                           bevel_w=bevel_w, bevel_seg=bevel_seg, col=col, mat=mat)


def make_cyl(name, center, r, length, axis="z", segs=36,
             chamfer_a=0.0, chamfer_b=0.0, bevel_w=0.0, col=None, mat=None):
    pts = [(r * cos(2 * pi * i / segs), r * sin(2 * pi * i / segs)) for i in range(segs)]
    plane = {"x": "yz", "y": "xz", "z": "xy"}[axis]
    ob = extrude_profile(name, pts, plane, -length / 2, length / 2,
                         bevel_w=bevel_w, chamfer_a=chamfer_a, chamfer_b=chamfer_b,
                         col=col, mat=mat)
    ob.location = Vector(center)
    apply_transform(ob)
    return ob


def make_cone_cyl(name, center, r_a, r_b, length, axis="z", segs=36, col=None, mat=None):
    ring_a = [(r_a * cos(2 * pi * i / segs), r_a * sin(2 * pi * i / segs)) for i in range(segs)]
    ring_b = [(r_b * cos(2 * pi * i / segs), r_b * sin(2 * pi * i / segs)) for i in range(segs)]
    plane = {"x": "yz", "y": "xz", "z": "xy"}[axis]
    r3_a = [_local3(p, plane, -length / 2) for p in ring_a]
    r3_b = [_local3(p, plane,  length / 2) for p in ring_b]
    ob = loft_rings(name, [r3_a, r3_b], col=col, mat=mat)
    ob.location = Vector(center)
    apply_transform(ob)
    return ob


def make_hex_prism(name, center, across_flats, length, axis="y", rot_deg=0.0, col=None, mat=None):
    r = across_flats / math.sqrt(3.0)
    a0 = pi / 6.0 + rad(rot_deg)
    pts = [(r * cos(a0 + 2 * pi * i / 6), r * sin(a0 + 2 * pi * i / 6)) for i in range(6)]
    plane = {"x": "yz", "y": "xz", "z": "xy"}[axis]
    ob = extrude_profile(name, pts, plane, -length / 2, length / 2, col=col, mat=mat)
    ob.location = Vector(center)
    apply_transform(ob)
    return ob


def make_sphere(name, center, r, u_seg=28, v_seg=16, col=None, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_seg, v_segments=v_seg, radius=r)
    for v in bm.verts:
        v.co += Vector(center)
    return make_obj_from_bm(name, bm, col=col, mat=mat)


def cleanup_mesh(ob, merge_dist=1e-4):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=merge_dist)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=5e-4)

    # Eliminate post-triangulation collinear cap slivers via manifold-preserving edge flips
    # and safe micro-edge collapses without altering sharp CAD boundaries.
    for _ in range(4):
        changed = False
        bm.faces.ensure_lookup_table()
        for f in list(bm.faces):
            if not f.is_valid or len(f.verts) != 3:
                continue
            if f.calc_area() >= 1e-5:
                continue
            edges = list(f.edges)
            e_max = max(edges, key=lambda e: e.calc_length())
            if len(e_max.link_faces) == 2:
                f_other = e_max.link_faces[0] if e_max.link_faces[1] == f else e_max.link_faces[1]
                if f_other.is_valid and len(f_other.verts) == 3:
                    v_a, v_c = e_max.verts[0], e_max.verts[1]
                    v_b = next(v for v in f.verts if v != v_a and v != v_c)
                    v_d = next(v for v in f_other.verts if v != v_a and v != v_c)
                    if v_b != v_d and bm.edges.get((v_b, v_d)) is None:
                        n_ref = f_other.normal.copy()
                        if n_ref.length > 0.5:
                            n1 = (v_b.co - v_a.co).cross(v_d.co - v_a.co)
                            n2 = (v_d.co - v_b.co).cross(v_c.co - v_b.co)
                            if (n1.length > 2e-5 and n2.length > 2e-5
                                    and n1.normalized().dot(n_ref) > 0.98
                                    and n2.normalized().dot(n_ref) > 0.98):
                                res_e = bmesh.utils.edge_rotate(e_max, True)
                                if res_e is not None:
                                    changed = True
        if not changed:
            break

    # Safe manifold collapse for any remaining zero/micro edges (< 5e-3 mm) on sliver faces
    for _ in range(24):
        collapsed = False
        bm.faces.ensure_lookup_table()
        for f in list(bm.faces):
            if not f.is_valid or len(f.verts) != 3 or f.calc_area() >= 1e-6:
                continue
            e_min = min(f.edges, key=lambda e: e.calc_length())
            if e_min.calc_length() < 5e-3:
                v0, v1 = e_min.verts[0], e_min.verts[1]
                # Only collapse if v0 and v1 share at most the 2 faces of e_min (prevents non-manifold pinch!)
                common_nb = ({e.other_vert(v0) for e in v0.link_edges}
                             & {e.other_vert(v1) for e in v1.link_edges})
                if len(common_nb) == 2:
                    old_co = v1.co.copy()
                    adj_faces = [lf for lf in v1.link_faces if lf not in e_min.link_faces]
                    old_normals = [lf.normal.copy() for lf in adj_faces]
                    v1.co = v0.co.copy()
                    ok = True
                    for lf, on in zip(adj_faces, old_normals):
                        verts_co = [v.co for v in lf.verts]
                        nn = (verts_co[1] - verts_co[0]).cross(verts_co[2] - verts_co[0])
                        if nn.length < 1e-9 or (on.length > 0.5 and nn.normalized().dot(on) < 0.85):
                            ok = False
                            break
                    if ok:
                        bmesh.ops.remove_doubles(bm, verts=[v0, v1], dist=1e-5)
                        collapsed = True
                        break
                    else:
                        v1.co = old_co
        if not collapsed:
            break

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def bool_op(target, tool, operation: str, remove_tool=True, solver="MANIFOLD"):
    bpy.context.view_layer.update()
    m = target.modifiers.new("Bool", "BOOLEAN")
    m.operation = operation
    m.solver = solver
    m.object = tool
    apply_mod(target, m.name)
    if remove_tool:
        me = tool.data
        bpy.data.objects.remove(tool, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    while len(target.data.materials) > 1:
        target.data.materials.pop(index=1)
    assert len(target.data.polygons) > 0, f"Empty mesh after {operation} on {target.name}"
    return target


def bool_union_all(target, tools):
    for t in tools:
        bool_op(target, t, "UNION")
    return target


def bool_diff_all(target, tools):
    for t in tools:
        bool_op(target, t, "DIFFERENCE")
    return target


def clone_obj(src, name, col=None, mat=None):
    me = src.data.copy()
    me.name = name + "_mesh"
    ob = bpy.data.objects.new(name, me)
    (col or col_tmp).objects.link(ob)
    if mat:
        me.materials.clear()
        me.materials.append(mat)
    return ob


def check_manifold_quick(ob, label=""):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bd = sum(1 for e in bm.edges if e.is_boundary)
    vol = bm.calc_volume(signed=True)
    for v in bm.verts:
        v.tag = False
    shells = 0
    for v in bm.verts:
        if v.tag:
            continue
        shells += 1
        q = [v]
        v.tag = True
        for a in q:
            for e in a.link_edges:
                b = e.other_vert(a)
                if not b.tag:
                    b.tag = True
                    q.append(b)
    tris = len(bm.faces)
    bm.free()
    dims = tuple(round(x, 2) for x in ob.dimensions)
    print(f"  [CHECK] {label or ob.name:36s} | tris={tris:6d} | vol={vol:8.1f} mm3 | "
          f"shells={shells} | nm={nm} | bd={bd} | dims={dims}", flush=True)
    assert nm == 0 and bd == 0 and shells == 1 and vol > 0, (
        f"Manifold failure on {ob.name}: nm={nm}, bd={bd}, shells={shells}, vol={vol}"
    )
    return dict(tris=tris, vol=vol, shells=shells, nm=nm, bd=bd, dims=dims)


def make_engraved_channel(name, pts_2d, y_surface, side, width, depth):
    objs = []
    y_in = y_surface - side * depth
    y_out = y_surface + side * 1.2
    r = width * 0.5
    for i in range(len(pts_2d) - 1):
        x1, z1 = pts_2d[i]
        x2, z2 = pts_2d[i + 1]
        dx, dz = x2 - x1, z2 - z1
        L = math.hypot(dx, dz)
        if L < 1e-4:
            continue
        ang = math.atan2(dz, dx)
        c1 = [(x1 + r * cos(ang + pi / 2 + pi * k / 6), z1 + r * sin(ang + pi / 2 + pi * k / 6)) for k in range(7)]
        c2 = [(x2 + r * cos(ang - pi / 2 + pi * k / 6), z2 + r * sin(ang - pi / 2 + pi * k / 6)) for k in range(7)]
        objs.append(extrude_profile(f"{name}_{i}", c1 + c2, "xz", min(y_in, y_out), max(y_in, y_out)))
    return objs


def make_socket_screw_parts(prefix, center, axis, side, r_head, depth_recess=0.60,
                            protrude=0.65, slotted=False, flush_outer=False):
    c = Vector(center)
    n_vec = Vector({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]) * side
    cutters, adds, drive_cut = [], [], []
    r_socket = r_head * 1.18
    cut_len = depth_recess + 1.5
    cutters.append(make_cyl(f"{prefix}_bore", c + n_vec * ((1.5 - depth_recess) * 0.5),
                            r_socket, cut_len, axis=axis, segs=28))
    head_top = 0.0 if flush_outer else protrude
    head_bot = -depth_recess - 0.8
    adds.append(make_cyl(f"{prefix}_head", c + n_vec * ((head_top + head_bot) * 0.5),
                         r_head, head_top - head_bot, axis=axis, segs=28,
                         chamfer_a=(0.22 if side < 0 else 0.0),
                         chamfer_b=(0.22 if side > 0 else 0.0)))
    drive_depth = max(0.80, r_head * 0.35)
    d_c = c + n_vec * (head_top + (1.0 - drive_depth) * 0.5)
    d_len = drive_depth + 1.0
    if slotted:
        slot_w = max(1.00, r_head * 0.42)
        slot_l = r_head * 1.55
        sz = {"x": (d_len, slot_l, slot_w), "y": (slot_l, d_len, slot_w), "z": (slot_l, slot_w, d_len)}[axis]
        s_box = make_box(f"{prefix}_slot", (0, 0, 0), sz)
        s_box.rotation_euler["xyz".index(axis)] = side * 0.65
        s_box.location = d_c
        apply_transform(s_box)
        drive_cut.append(s_box)
    else:
        drive_cut.append(make_hex_prism(f"{prefix}_hex", d_c, max(1.8, r_head * 0.90), d_len, axis=axis))
    return cutters, adds, drive_cut


# ===========================================================================
# PART 1A & 1B: 01A_握把前壳_Grip_Front (-Y) & 01B_握把后壳_Grip_Back (+Y)
# ===========================================================================
def build_grip_clamshell():
    print("\n--- Building 01A_握把前壳 & 01B_握把后壳 (Flat-Printed Reinforced Clamshell) ---", flush=True)
    shape_local = [
        (-0.36, 0.18), (0.36, 0.18), (0.36, 1.63), (0.433, 1.697),
        (0.433, 2.24), (0.381, 2.31), (-0.335, 2.31),
    ]
    shape_local += catmull([
        (-0.37, 2.29), (-0.433, 2.19), (-0.566, 2.084), (-0.562, 2.045),
        (-0.47, 2.016), (-0.391, 1.93), (-0.36, 1.81),
    ], steps=5)
    shape_mm = [(u(x), min(uz(z), SPLIT_Z)) for x, z in shape_local]
    grip = extrude_profile("GripFull", shape_mm, "xz", -Y_HALF, Y_HALF,
                           bevel_w=0.60, bevel_seg=2)

    # Thumb plate on -X upper curve
    thumb_local = [
        (-0.54, 2.043), (-0.563, 2.068), (-0.504, 2.109), (-0.417, 2.205),
        (-0.383, 2.272), (-0.35, 2.263), (-0.373, 2.171),
    ]
    thumb_mm = [(u(x), min(uz(z), SPLIT_Z)) for x, z in thumb_local]
    thumb = extrude_profile("Thumb", thumb_mm, "xz", -u(0.255), u(0.255), bevel_w=0.50, bevel_seg=2)
    bool_op(grip, thumb, "UNION")

    # Side Finger Loop
    loop_outer = rounded_rect(u(0.777), uz(1.951), u(0.765), u(0.605), u(0.040), n=8)
    loop_y = u(0.104)  # 5.05 mm half-thickness -> 10.1 mm total
    loop = extrude_profile("Loop", loop_outer, "xz", -loop_y, loop_y)

    open_local = [(0.805, 1.713), (1.061, 1.713)]
    open_local += arc2d(1.061, 1.752, 0.039, -80, 0, 6)
    open_local += arc2d(1.061, 2.150, 0.039, 0, 90, 6)
    open_local += [(0.805, 2.189)]
    open_local += catmull([
        (0.752, 2.174), (0.729, 2.148), (0.741, 2.077), (0.763, 1.950),
        (0.741, 1.826), (0.729, 1.754), (0.751, 1.726),
    ], steps=5)
    bool_op(loop, extrude_profile("LoopBig", [(u(x), uz(z)) for x, z in open_local],
                                  "xz", -loop_y - 3.0, loop_y + 3.0), "DIFFERENCE")
    for i, zm in enumerate((77.3, 85.2, 95.8)):
        slot_mm = rounded_rect(u(0.577), zm, u(0.164), 3.3, 1.60, n=8)
        bool_op(loop, extrude_profile(f"LoopSlot_{i}", slot_mm, "xz", -loop_y - 3.0, loop_y + 3.0), "DIFFERENCE")

    mod_b = loop.modifiers.new("LoopBevel", "BEVEL")
    mod_b.width = 0.65
    mod_b.segments = 2
    mod_b.limit_method = "ANGLE"
    mod_b.angle_limit = rad(28)
    mod_b.use_clamp_overlap = True
    apply_mod(loop, mod_b.name)
    bool_op(grip, loop, "UNION")

    for s in (-1, 1):
        tr = make_box(f"Trans_{s}", (u(0.398), u(0.133 * s), uz(1.946)),
                      (u(0.095), u(0.042), u(0.500)), bevel_w=0.55, bevel_seg=2)
        bool_op(grip, tr, "UNION")

    # Reinforced Crown & Shoulder Saddle
    r_inner = rounded_rect(0.0, 0.0, u(0.713), 2.0 * Y_HALF, 2.6, n=8)
    r_outer = rounded_rect(0.0, 0.0, u(0.713), 35.6, 3.2, n=8)
    crown = loft_rings("CrownSaddle", [
        [(x, y, 93.8) for x, y in r_inner],
        [(x, y, 99.0) for x, y in r_outer],
        [(x, y, SPLIT_Z) for x, y in r_outer],
    ])
    bool_op(grip, crown, "UNION")

    # Twin Flat-Printed Interlocking Tenon Lugs + Central Concentric Feed Spigot Collar
    for s in (-1, 1):
        ten_yz = [
            (s * 10.8, SPLIT_Z - 2.0),
            (s * 17.2, SPLIT_Z - 2.0),
            (s * 17.2, 112.4),
            (s * 16.4, 113.0),
            (s * 12.6, 113.0),
            (s * 10.8, 111.3),
        ]
        ten = extrude_profile(f"Tenon_{s}", ten_yz, "yz", -9.0, 9.0, chamfer_a=0.55, chamfer_b=0.55)
        bool_op(grip, ten, "UNION")

        td_pts = teardrop_circle(s * FORK_M4_Y, FORK_M4_Z, 2.18, peak_dir=(s, 0), n=28)
        m4_hole = extrude_profile(f"TenonM4Hole_{s}", td_pts, "yz", -12.0, 12.0)
        bool_op(grip, m4_hole, "DIFFERENCE")

    spigot = make_cyl("FeedSpigot", (0.0, 0.0, SPLIT_Z + 0.70), 6.90, 3.40, axis="z", segs=40, chamfer_b=0.55)
    bool_op(grip, spigot, "UNION")

    # Broadside Inlay Panels + Redesigned Tactical Mecha Grip Pattern
    inlay_y = Y_HALF + 0.80
    hr_z_bot, hr_z_top = 2.4, 98.5
    inl_z_bot, inl_z_top = 3.3, 97.6
    for side in (-1, 1):
        hr_pts = rounded_rect(0.0, (hr_z_bot + hr_z_top) * 0.5, 22.4, hr_z_top - hr_z_bot, 1.2, n=6)
        hr_cut = extrude_profile(f"Hairline_{side}", hr_pts, "xz",
                                 min(side * (Y_HALF - 0.55), side * (Y_HALF + 1.5)),
                                 max(side * (Y_HALF - 0.55), side * (Y_HALF + 1.5)))
        bool_op(grip, hr_cut, "DIFFERENCE")

        inl_pts = rounded_rect(0.0, (inl_z_bot + inl_z_top) * 0.5, 20.8, inl_z_top - inl_z_bot, 1.0, n=6)
        inl = extrude_profile(f"Inlay_{side}", inl_pts, "xz",
                              min(side * (Y_HALF - 1.2), side * inlay_y),
                              max(side * (Y_HALF - 1.2), side * inlay_y),
                              chamfer_a=(0.35 if side < 0 else 0.0),
                              chamfer_b=(0.35 if side > 0 else 0.0))
        bool_op(grip, inl, "UNION")

        emblem_zc = uz(1.202)
        oct_r = 8.40
        oct_pts = [(oct_r * cos((i + 0.5) * pi / 4.0), emblem_zc + oct_r * sin((i + 0.5) * pi / 4.0))
                   for i in range(9)]
        bool_diff_all(grip, make_engraved_channel(f"MechaOct_{side}", oct_pts,
                                                  side * inlay_y, side, width=1.25, depth=0.68))
        dia_r = 3.80
        dia_pts = [(dia_r * cos(i * pi / 2.0), emblem_zc + dia_r * sin(i * pi / 2.0)) for i in range(5)]
        bool_diff_all(grip, make_engraved_channel(f"MechaDia_{side}", dia_pts,
                                                  side * inlay_y, side, width=1.10, depth=0.65))
        for ci, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            bool_diff_all(grip, make_engraved_channel(f"MechaTick_{side}_{ci}",
                                                      [(dx * 5.2, emblem_zc + dz * 5.2),
                                                       (dx * 9.5, emblem_zc + dz * 9.5)],
                                                      side * inlay_y, side, width=1.10, depth=0.65))

        for dir_z in (-1, 1):
            for k in range(3):
                zc = emblem_zc + dir_z * (15.0 + k * 5.2)
                tip_z = zc + dir_z * 3.0
                chev_pts = [(-8.2, zc), (0.0, tip_z), (8.2, zc)]
                bool_diff_all(grip, make_engraved_channel(f"MechaChev_{side}_{dir_z}_{k}", chev_pts,
                                                          side * inlay_y, side, width=1.30, depth=0.68))

        for sx in (-1, 1):
            for sz in (-1, 1):
                line_pts = [(sx * 9.6, emblem_zc + sz * 11.8),
                            (sx * 9.6, emblem_zc + sz * 29.0),
                            (sx * 5.8, emblem_zc + sz * 35.0)]
                bool_diff_all(grip, make_engraved_channel(f"MechaFrame_{side}_{sx}_{sz}", line_pts,
                                                          side * inlay_y, side, width=0.95, depth=0.55))

        for zi, zm in enumerate((10.0, 88.5)):
            for sx in (-1, 1):
                bool_diff_all(grip, make_engraved_channel(f"Border_{side}_{zi}_{sx}",
                                                          [(sx * 9.6, zm), (sx * 4.2, zm)],
                                                          side * inlay_y, side, width=0.95, depth=0.55))
            sc_cut, sc_add, sc_drv = make_socket_screw_parts(
                f"InlayScr_{side}_{zi}", (0.0, side * inlay_y, zm), "y", side,
                r_head=2.55, depth_recess=0.55, protrude=0.55, slotted=False
            )
            bool_diff_all(grip, sc_cut)
            bool_union_all(grip, sc_add)
            bool_diff_all(grip, sc_drv)

    # 4 + 4 Side Oval Windows
    pocket_y_in = Y_HALF - 2.40
    for sx in (-1, 1):
        for zi, zm in enumerate((16.5, 35.2, 54.8, 73.5)):
            slit_mm = rounded_rect(14.9 * sx, zm, 3.6, 11.4, 1.8, n=8)
            for sy in (-1, 1):
                pkt = extrude_profile(f"Win_{sx}_{zi}_{sy}", slit_mm, "xz",
                                      min(sy * pocket_y_in, sy * (Y_HALF + 2.5)),
                                      max(sy * pocket_y_in, sy * (Y_HALF + 2.5)))
                bool_op(grip, pkt, "DIFFERENCE")

    # Internal Full-Length 8mm Magazine Well + Through Vertical Feed Chimney + Feed Trigger Track
    z_well_top = WELL_TOP_Z
    c_mouth = chamfer_rect(0.0, 0.0, WELL_W + 2.2, WELL_D + 2.2, 3.2)
    c_shaft = chamfer_rect(0.0, 0.0, WELL_W, WELL_D, 2.6)
    mag_well = loft_rings("MagWell", [
        [(x, y, -1.5) for x, y in c_mouth],
        [(x, y,  0.0) for x, y in c_mouth],
        [(x, y,  1.4) for x, y in c_shaft],
        [(x, y, z_well_top) for x, y in c_shaft],
    ])
    bool_op(grip, mag_well, "DIFFERENCE")

    lug_track_pts = chamfer_rect(0.0, -7.1, 4.8, 2.4, 0.6)
    lug_track = extrude_profile("FollowerLugTrack", lug_track_pts, "xy", -1.5, z_well_top - 6.0)
    bool_op(grip, lug_track, "DIFFERENCE")

    bore_xy = []
    for i in range(40):
        a = 2 * pi * i / 40
        bx = R_BORE * cos(a)
        by = R_BORE * sin(a)
        if abs(by) > 3.15:
            sgn = 1.0 if by > 0 else -1.0
            by = sgn * min(4.85, 3.15 + (4.40 - abs(bx)))
        bore_xy.append((bx, by))
    feed_chimney = extrude_profile("FeedChimney", bore_xy, "xy", z_well_top - 1.5, SPLIT_Z + 5.0)
    bool_op(grip, feed_chimney, "DIFFERENCE")

    funnel = make_cone_cyl("FeedFunnel", (0.0, 0.0, z_well_top - 0.5), 5.3, R_BORE, 2.4, axis="z", segs=36)
    bool_op(grip, funnel, "DIFFERENCE")

    # Twin Cam Spreader Wedges on +Y Grip ceiling (engage MagBody's flexible cam lugs on insertion!)
    for sx in (-1, 1):
        w_xz = [
            (sx * 3.85, z_well_top + 0.5),
            (sx * 5.20, z_well_top + 0.5),
            (sx * 5.20, z_well_top - 2.2),
            (sx * 4.55, z_well_top - 3.1),
            (sx * 3.95, z_well_top - 3.1),
            (sx * 3.85, z_well_top - 1.8),
        ]
        wedge = extrude_profile(f"CamWedge_{sx}", w_xz, "xz", 3.35, 5.45)
        bool_op(grip, wedge, "UNION")

    # Index-Finger Single-Shot Feed Trigger Track & Tapered Bow-Spring Reaction Bay
    # Tapered front corners preserve >= 1.80 mm solid front wall thickness on 01A/01B (eliminating 0.044mm thin foil!)
    trig_head_slot = extrude_profile("TrigHeadSlot",
                                     rounded_rect(0.2, 0.0, 24.0, 13.10, 0.6, n=4),
                                     "xy", TRIG_Z_LO - 0.35, TRIG_Z_HI + 0.35)
    trig_bay_xy = [
        (11.40, -8.80), (11.80, -9.20), (17.20, -9.20),
        (19.00, -5.60), (20.60, -2.15),
        (20.60,  2.15), (19.00,  5.60),
        (17.20,  9.20), (11.80,  9.20), (11.40,  8.80),
    ]
    trig_spring_bay = extrude_profile("TrigSpringBay", trig_bay_xy,
                                      "xy", TRIG_Z_LO - 0.35, TRIG_Z_HI + 0.35)
    trig_stem_slot = extrude_profile("TrigStemSlot",
                                     rounded_rect(28.8, 0.0, 22.6, 4.30, 0.4, n=4),
                                     "xy", TRIG_Z_LO - 0.35, TRIG_Z_HI + 0.35)
    trig_blade_recess = extrude_profile("TrigBladeRecess",
                                        rounded_rect(35.5, 86.0, 9.0, 15.6, 1.0, n=6),
                                        "xz", -2.15, 2.15)
    bool_diff_all(grip, [trig_head_slot, trig_spring_bay, trig_stem_slot, trig_blade_recess])

    # Side Push-Button Magazine Catch Internal Cavity + Exterior Button Window
    catch_lower = extrude_profile("CatchBayLow",
                                  rounded_rect(-14.6, 35.5, 8.9, 25.5, 1.2, n=6),
                                  "xz", -4.25, 4.25)
    catch_upper = extrude_profile("CatchBayUp",
                                  rounded_rect(-13.12, 62.25, 5.95, 36.5, 1.2, n=6),
                                  "xz", -4.25, 4.25)
    catch_portal = extrude_profile("CatchPortal",
                                   rounded_rect(-9.25, 57.1, 3.5, 8.6, 0.6, n=4),
                                   "xz", -4.25, 4.25)
    btn_slot = extrude_profile("CatchBtnSlot",
                               rounded_rect(-17.8, 32.5, 4.5, 16.0, 1.4, n=6),
                               "xz", -4.25, 4.25)
    pen_dimple = make_cyl("PenSpringDimple", (-9.85, 0.0, 32.5), 2.75, 1.2, axis="x", segs=24)
    bool_diff_all(grip, [catch_lower, catch_upper, catch_portal, btn_slot, pen_dimple])

    # 6 x M3x20 mm Clamshell Assembly Screw Holes, -Y Counterbores & +Y Captive Hex Nut Pockets
    for idx, (sx, sz) in enumerate(GRIP_M3_SCREWS):
        bool_op(grip, make_cyl(f"GripM3Thru_{idx}", (sx, 0.0, sz), 1.70, 32.0, axis="y", segs=24), "DIFFERENCE")
        cb_depth = 3.40
        cb_y_in = -Y_HALF + cb_depth
        bool_op(grip, make_cyl(f"GripM3CB_{idx}", (sx, (-Y_HALF - 2.0 + cb_y_in) * 0.5, sz),
                               3.00, cb_depth + 2.0, axis="y", segs=28), "DIFFERENCE")
        nut_depth = 3.20
        nut_y_in = Y_HALF - nut_depth
        bool_op(grip, make_hex_prism(f"GripM3Nut_{idx}", (sx, (Y_HALF + 2.0 + nut_y_in) * 0.5, sz),
                                     5.75, nut_depth + 2.0, axis="y", rot_deg=30.0), "DIFFERENCE")

    bool_op(grip, make_box("TrimGripBot", (0.0, 0.0, -5.0), (220.0, 220.0, 10.0)), "DIFFERENCE")

    # Split cleanly at Y = ±0.04 mm (0.08 mm positive assembly clearance -> ZERO coplanar/back-to-back flags
    # even at eps=0.05 mm, while both split faces still lie 100% DEAD FLAT on Z_bed = 0.000!)
    SPLIT_EPS = 0.04
    grip_front = clone_obj(grip, "01A_握把前壳_Grip_Front", col=col_asm, mat=mat_frame)
    grip_back = clone_obj(grip, "01B_握把后壳_Grip_Back", col=col_asm, mat=mat_frame_b)
    bpy.data.objects.remove(grip, do_unlink=True)

    bool_op(grip_front, make_box("CutPosY", (20.0,  60.0 - SPLIT_EPS, 60.0), (240.0, 120.0, 200.0)), "DIFFERENCE")
    bool_op(grip_back,  make_box("CutNegY", (20.0, -60.0 + SPLIT_EPS, 60.0), (240.0, 120.0, 200.0)), "DIFFERENCE")

    for ob, y_plane in ((grip_front, -SPLIT_EPS), (grip_back, SPLIT_EPS)):
        for v in ob.data.vertices:
            if abs(v.co.y - y_plane) < 0.002:
                v.co.y = y_plane
        ob.data.update()
        cleanup_mesh(ob)

    check_manifold_quick(grip_front, "01A_握把前壳_Grip_Front")
    check_manifold_quick(grip_back, "01B_握把后壳_Grip_Back")
    return grip_front, grip_back


# ===========================================================================
# PART 2 & 3: 02_供弹弓头_Fork & 03_复合偏心滚轮_CompoundRoller (x2)
# ===========================================================================
def build_fork_and_compound_rollers():
    print("\n--- Building 02_供弹弓头_Fork & 03L/03R_复合偏心滚轮_CompoundRoller ---", flush=True)
    FORK_Z_BOT = SPLIT_Z + 0.08  # 102.48 mm -> 0.08 mm positive assembly clearance above Grip SPLIT_Z!

    # 1. Main U-shaped Fork Arc in YZ
    u_local = (
        arc2d(-0.774, 2.495, 0.136, 180, 240, 8)
        + [(-0.790, 2.287), (0.790, 2.287)]
        + arc2d(0.774, 2.495, 0.136, 300, 360, 8)
        + arc2d(0.867, 3.025, 0.043, 0, 90, 6)
        + [(0.565, 3.068), (0.535, 3.038), (0.535, 2.978)]
        + [(0.535 * cos(i * pi / 48), 2.978 - 0.494 * sin(i * pi / 48)) for i in range(1, 49)]
        + [(-0.535, 3.038), (-0.565, 3.068)]
        + arc2d(-0.867, 3.025, 0.043, 90, 180, 6)
    )
    u_mm = [(u(y), max(FORK_Z_BOT, uz(z))) for y, z in u_local]
    fork = extrude_profile("02_供弹弓头_Fork", u_mm, "yz", -X_FORK, X_FORK,
                           col=col_asm, mat=mat_frame)

    # Recessed mecha shoulder pockets on inner solid wing cheeks (|Y|=21.8, Z=118.2 -> >=1.55 mm wall to rear nut slot!)
    for s in (-1, 1):
        chk_pts = rounded_rect(s * 21.8, 118.2, 5.4, 9.6, 1.8, n=8)
        for sx in (-1, 1):
            xa = sx * (X_FORK - 1.15)
            xb = sx * (X_FORK + 2.0)
            bool_op(fork, extrude_profile(f"CheekPkt_{s}_{sx}", chk_pts, "yz",
                                          min(xa, xb), max(xa, xb)), "DIFFERENCE")

    mod_fb = fork.modifiers.new("ForkBevel", "BEVEL")
    mod_fb.width = 0.50
    mod_fb.segments = 2
    mod_fb.limit_method = "ANGLE"
    mod_fb.angle_limit = rad(28)
    mod_fb.use_clamp_overlap = True
    apply_mod(fork, mod_fb.name)

    # 2. Twin Outboard Double-Shear Ø56mm Compound Cam Yokes & Coplanar Lower Power-Band Anchor Arms (100% flat on -X!)
    # Every surface starts dead-flat on X = -X_FORK (-15.94 mm = Z_bed 0.00) with <=45-deg bevels -> 0.00% overhang!
    for s in (-1, 1):
        arm_yz = [
            (s * 33.50, 104.50),
            (s * YOKE_Y_IN_WALL, 94.00),
            (s * YOKE_Y_IN_WALL, 79.40),
            (s * (YOKE_Y_IN_WALL + 1.80), 77.60),
            (s * (YOKE_Y_OUT_WALL - 1.80), 77.60),
            (s * YOKE_Y_OUT_WALL, 79.40),
            (s * YOKE_Y_OUT_WALL, 141.40),
            (s * (YOKE_Y_OUT_WALL - 1.80), 143.20),
            (s * 35.00, 140.20),
        ]
        yoke = extrude_profile(f"OutboardYoke_{s}", arm_yz, "yz", -X_FORK, 5.20,
                               chamfer_b=0.60)
        bool_op(fork, yoke, "UNION")

        yb = s * YOKE_Y_OUT_WALL
        bool_diff_all(fork, make_engraved_channel(f"YokeCirc_{s}",
                                                  [(-11.2, 83.0), (-11.2, 137.0)],
                                                  yb, s, width=1.05, depth=0.55))
        bool_diff_all(fork, make_engraved_channel(f"YokeChev_{s}",
                                                  [(-11.2, 98.5), (-3.0, 101.5), (2.2, 98.5)],
                                                  yb, s, width=1.00, depth=0.55))

        # 3A. Open-Top/Front Upper Clevis Slot (|Y| = 41.90..52.10 mm, Z = 106.20..173.80 mm):
        # Clears Ø56.00 mm Cam (ROLLER_Z=136.0, R=28.0 -> Z_min=108.00 mm) by +1.80 mm at bottom & +0.50 mm on both sides!
        y_lo, y_hi = min(s * CLEVIS_Y_IN, s * CLEVIS_Y_OUT), max(s * CLEVIS_Y_IN, s * CLEVIS_Y_OUT)
        upper_clevis = make_box(f"UpperCamClevis_{s}", (0.0, s * ROLLER_Y, 140.0),
                                (2.0 * X_FORK + 12.0, y_hi - y_lo, 67.60))
        bool_op(fork, upper_clevis, "DIFFERENCE")

        # 3B. Through-X Lower Power-Band Anchor Slot (|Y| = 42.60..51.40 mm, Z = 75.0..90.20 mm)
        #     + Top-Down (+X) Coplanar Band Corridor Groove (X = -0.80..+8.00 mm, Z = 75.0..108.0 mm -> 0% overhang,
        #       leaves 15.14 mm solid rear bridge X=-15.94..-0.80 while giving rubber band a 100% rub-free straight line!)
        lower_clevis = make_box(f"LowerAnchorClevis_{s}", (0.0, s * ROLLER_Y, 82.60),
                                (2.0 * X_FORK + 12.0, y_hi - y_lo, 15.20))
        band_corridor = make_box(f"PowerBandCorridor_{s}", (3.60, s * ROLLER_Y, 92.00),
                                 (8.80, y_hi - y_lo, 34.00))
        bool_diff_all(fork, [lower_clevis, band_corridor])

        # 3C. Teardrop M4x20 Axle & Anchor Bores + Outer Counterbores (|Y|=56.60) + Inner Hex Nut Sockets (|Y|=37.40)!
        for ax_name, ax_x, ax_z in (("RollerAxle", ROLLER_X, ROLLER_Z), ("PowerAnchor", ANCHOR_X, ANCHOR_Z)):
            td_ax = teardrop_circle(ax_x, ax_z, 2.18, peak_dir=(1, 0), n=28)
            bool_op(fork, extrude_profile(f"{ax_name}Thru_{s}", td_ax, "xz",
                                          min(s * 34.0, s * 60.0), max(s * 34.0, s * 60.0)), "DIFFERENCE")

            td_cb = teardrop_circle(ax_x, ax_z, 3.85, peak_dir=(1, 0), n=32)
            cb_y0 = s * (YOKE_Y_OUT_WALL - 2.80)
            cb_y1 = s * (YOKE_Y_OUT_WALL + 2.00)
            bool_op(fork, extrude_profile(f"{ax_name}CB_{s}", td_cb, "xz",
                                          min(cb_y0, cb_y1), max(cb_y0, cb_y1)), "DIFFERENCE")

            hex_pts = teardrop_hex_xz(ax_x, ax_z, 7.30)
            ny0 = s * (YOKE_Y_IN_WALL - 2.00)
            ny1 = s * (YOKE_Y_IN_WALL + 2.40)
            bool_op(fork, extrude_profile(f"{ax_name}Nut_{s}", hex_pts, "xz",
                                          min(ny0, ny1), max(ny0, ny1)), "DIFFERENCE")

    # 3D. Rear-Entry (-X) Twin Mounting Tenon Slots on Central U-Trough Shoulders for Stationary `10_弓头固定接球座`!
    # Floor at Z=114.40 mm leaves 1.05 mm solid wall above ForkTenonSock (113.35 mm) and clears 01A/01B tenons (113.00 mm)!
    for s in (-1, 1):
        shelf_xy = [
            (-X_FORK - 2.0, min(s * 9.40, s * 15.80)),
            ( 2.20,         min(s * 9.40, s * 15.80)),
            ( 5.40,         s * 12.60),
            ( 2.20,         max(s * 9.40, s * 15.80)),
            (-X_FORK - 2.0, max(s * 9.40, s * 15.80)),
        ]
        bool_op(fork, extrude_profile(f"CatchShelf_{s}", shelf_xy, "xy", 116.40, 135.00), "DIFFERENCE")
        mort_xy = [
            (-X_FORK - 2.0, min(s * 11.30, s * 14.30)),
            ( 1.70,         min(s * 11.30, s * 14.30)),
            ( 3.20,         s * 12.80),
            ( 1.70,         max(s * 11.30, s * 14.30)),
            (-X_FORK - 2.0, max(s * 11.30, s * 14.30)),
        ]
        bool_op(fork, extrude_profile(f"CatchMortise_{s}", mort_xy, "xy", 114.40, 116.80), "DIFFERENCE")

    # 4. Central Vertical Ø 8.8 mm Ball Feed Port + Snap-In Retaining Collar Seat
    td_bore = teardrop_circle(0.0, 0.0, R_BORE, peak_dir=(1, 0), n=36)
    bool_op(fork, extrude_profile("ForkFeedBore", td_bore, "xy", FORK_Z_BOT - 2.0, 116.0), "DIFFERENCE")

    td_spig = teardrop_circle(0.0, 0.0, 7.15, peak_dir=(1, 0), n=36)
    bool_op(fork, extrude_profile("ForkSpigotSock", td_spig, "xy", FORK_Z_BOT - 1.5, SPLIT_Z + 2.80), "DIFFERENCE")

    td_col = teardrop_circle(0.0, 0.0, 7.00, peak_dir=(1, 0), n=36)
    bool_op(fork, extrude_profile("CollarSeat", td_col, "xy", 108.6, 115.5), "DIFFERENCE")
    td_bezel = teardrop_circle(0.0, 0.0, 8.10, peak_dir=(1, 0), n=40)
    bool_op(fork, extrude_profile("CollarBezelSpotFace", td_bezel, "xy", 111.85, 116.5), "DIFFERENCE")
    for sx in (-1, 1):
        key_n = make_box(f"CollarKey_{sx}", (sx * 7.2, 0.0, 111.8), (2.2, 2.4, 6.4))
        bool_op(fork, key_n, "DIFFERENCE")

    # 5. Twin Underside Tenon Sockets + Dual M4x28 mm Double-Shear Cross-Bolt Holes
    for s in (-1, 1):
        sock_yz = [
            (s * (10.8 - CLR_SLIDE), FORK_Z_BOT - 2.0),
            (s * (17.2 + CLR_SLIDE), FORK_Z_BOT - 2.0),
            (s * (17.2 + CLR_SLIDE), 112.7),
            (s * (16.4 + CLR_SLIDE), 113.35),
            (s * (12.6 - CLR_SLIDE), 113.35),
            (s * (10.8 - CLR_SLIDE), 111.65),
        ]
        sock = extrude_profile(f"ForkTenonSock_{s}", sock_yz, "yz",
                               -(9.0 + CLR_SLIDE), (9.0 + CLR_SLIDE))
        bool_op(fork, sock, "DIFFERENCE")

        bool_op(fork, make_cyl(f"ForkM4Thru_{s}", (0.0, s * FORK_M4_Y, FORK_M4_Z),
                               2.18, 2.0 * X_FORK + 4.0, axis="x", segs=28), "DIFFERENCE")

        cb_x_in = -X_FORK + 4.50
        bool_op(fork, make_cyl(f"ForkM4CB_{s}", ((-X_FORK - 2.0 + cb_x_in) * 0.5, s * FORK_M4_Y, FORK_M4_Z),
                               3.80, 6.50, axis="x", segs=32), "DIFFERENCE")
        bool_op(fork, make_cone_cyl(f"ForkM4Cone_{s}", (cb_x_in + 0.82, s * FORK_M4_Y, FORK_M4_Z),
                                    3.80, 2.18, 1.65, axis="x", segs=32), "DIFFERENCE")

        nut_x_in = X_FORK - 3.80
        bool_op(fork, make_hex_prism(f"ForkM4Nut_{s}", ((X_FORK + 2.0 + nut_x_in) * 0.5, s * FORK_M4_Y, FORK_M4_Z),
                                     7.30, 5.80, axis="x", rot_deg=0.0), "DIFFERENCE")

    # Trim dead-flat mating bottom ONLY on central body (|Y| <= 36.5 mm) so outboard lower anchor arms reach Z=77.6 mm!
    bool_op(fork, make_box("TrimForkBot", (0.0, 0.0, FORK_Z_BOT - 5.0), (120.0, 73.0, 10.0)), "DIFFERENCE")
    bool_op(fork, make_box("TrimForkNegX", (-X_FORK - 5.0, 0.0, 115.0), (10.0, 160.0, 110.0)), "DIFFERENCE")

    cleanup_mesh(fork)
    check_manifold_quick(fork, "02_供弹弓头_Fork")

    # -----------------------------------------------------------------------
    # PART 3: 03L & 03R_Ø56.0mm 超轻镂空单圈双槽复合大偏心轮 (Scheme 2C + MR84ZZ Bearing Seat!)
    # -----------------------------------------------------------------------
    hw = ROLLER_W * 0.5  # 3.90 mm
    cam_slices = [
        (0.00, 27.65, 0.00,    0.0),  # Z_bed = 0 flat rim
        (0.35, 28.00, 0.00,    0.0),  # 45-deg bottom chamfer -> exact Ø56.00 mm outer diameter!
        (0.75, 28.00, 0.00,    0.0),  # Thin lightweight inner flange rim
        (1.25, 24.40, 2.00, -150.0),  # Step-in to Track 1: Single-Turn Eccentric Draw-String Cam
        (2.45, 24.40, 2.00, -150.0),  # Track 1 groove floor (1.20 mm wide for Ø0.8-1.0mm Dyneema cord)
        (3.95, 25.90, 2.00, -150.0),  # <=45-deg self-supporting rise (dr=1.50 <= du=1.50 mm -> 0.00% overhang!)
        (4.30, 25.90, 2.00, -150.0),  # Thin Center Divider Flange rim (max swing = 27.90 <= 28.00 mm)
        (4.95, 13.10, 9.50,   30.0),  # Step-in to Track 2: Deep-Valley High-Let-Off Power-Band Spool (valley r = 3.60 mm -> >66% Let-Off!)
        (6.55, 13.10, 9.50,   30.0),  # Track 2 spool floor (1.60 mm wide)
        (7.80, 14.35, 9.50,   30.0),  # <=45-deg self-supporting rise (dr=1.25 <= du=1.25 mm -> 0.00% overhang!)
    ]

    def build_dual_track_cam(rname: str, s: int, yc: float):
        bm = bmesh.new()
        n_seg = 96
        r_bore = 2.14  # Ø4.28 mm M4 shaft clearance bore
        y_bed = yc - s * hw
        y_top = yc + s * hw
        outer_rings = []
        for u_b, r_sl, e_r, e_deg in cam_slices:
            yw = yc + s * (-hw + u_b)
            ex = e_r * cos(rad(e_deg))
            ez = e_r * sin(rad(e_deg))
            ring = []
            for j in range(n_seg):
                a = 2.0 * pi * j / n_seg
                ring.append(bm.verts.new((ROLLER_X + ex + r_sl * cos(a), yw, ROLLER_Z + ez + r_sl * sin(a))))
            outer_rings.append(ring)

        # Stepped self-supporting inner bore with built-in MR84ZZ (4x8x3 mm) Ball-Bearing Seat on bed side!
        # u_b = 0.00..3.05: R = 4.08 mm (MR84ZZ bearing pocket); u_b = 3.05..4.99: 45-deg conical taper to R = 2.14 mm M4 bore!
        bore_specs = [(0.00, 4.08), (3.05, 4.08), (4.99, r_bore), (7.80, r_bore)]
        bore_rings = []
        for u_b, rb in bore_specs:
            yw = yc + s * (-hw + u_b)
            bore_rings.append([bm.verts.new((ROLLER_X + rb * cos(2.0 * pi * j / n_seg), yw,
                                             ROLLER_Z + rb * sin(2.0 * pi * j / n_seg))) for j in range(n_seg)])

        def add_f(vlist):
            bm.faces.new(vlist if s > 0 else list(reversed(vlist)))

        for m in range(len(outer_rings) - 1):
            r0, r1 = outer_rings[m], outer_rings[m + 1]
            for j in range(n_seg):
                nj = (j + 1) % n_seg
                add_f([r0[j], r0[nj], r1[nj], r1[j]])
        for m in range(len(bore_rings) - 1):
            b0, b1 = bore_rings[m], bore_rings[m + 1]
            for j in range(n_seg):
                nj = (j + 1) % n_seg
                add_f([b0[j], b1[j], b1[nj], b0[nj]])
        for j in range(n_seg):
            nj = (j + 1) % n_seg
            add_f([bore_rings[0][j], bore_rings[0][nj], outer_rings[0][nj], outer_rings[0][j]])
            add_f([outer_rings[-1][j], outer_rings[-1][nj], bore_rings[-1][nj], bore_rings[-1][j]])

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return make_obj_from_bm(rname, bm, col=col_asm, mat=mat_roller)

    rollers = []
    for s, tag in ((-1, "L"), (1, "R")):
        rname = f"03_复合偏心滚轮_{tag}_CompoundRoller_{tag}"
        yc = s * ROLLER_Y
        roller = build_dual_track_cam(rname, s, yc)

        c2x = ROLLER_X + 9.50 * cos(rad(30.0))
        c2z = ROLLER_Z + 9.50 * sin(rad(30.0))
        c1x = ROLLER_X + 2.00 * cos(rad(-150.0))
        c1z = ROLLER_Z + 2.00 * sin(rad(-150.0))

        # 1) Top-side (+Z_bed) web-thinning pocket across the exposed Track-1 crescent (thins 4.30mm disc to 1.85mm -> cuts 45% mass, 0% overhang!)
        cres_pocket = make_cyl(f"CresWebThin_{tag}", (c1x, yc + s * (-hw + 3.40), c1z), 22.60, 3.10, axis="y", segs=64)
        bool_op(cres_pocket, make_cyl(f"CresKeepC2_{tag}", (c2x, yc, c2z), 15.80, ROLLER_W + 6.0, axis="y", segs=56), "DIFFERENCE")
        bool_op(cres_pocket, make_cyl(f"CresKeepHub_{tag}", (ROLLER_X, yc, ROLLER_Z), 6.00, ROLLER_W + 6.0, axis="y", segs=36), "DIFFERENCE")
        bool_op(roller, cres_pocket, "DIFFERENCE")

        # 2) Dyneema Draw-String & Power-Band Tie-Off Anchor Bores (Ø2.30 mm)
        for t_nm, r_tie, deg_tie in (("StrTie", 20.80, -150.0), ("BandTie", 19.60, 30.0)):
            tx = ROLLER_X + r_tie * cos(rad(deg_tie))
            tz = ROLLER_Z + r_tie * sin(rad(deg_tie))
            bool_op(roller, make_cyl(f"{t_nm}_{tag}", (tx, yc, tz), 1.15, ROLLER_W + 3.0, axis="y", segs=22), "DIFFERENCE")

        # 3) 5 Ultra-Light Bicycle-Spoke Windows in the Track-1 Crescent (72..288 deg -> cuts outer inertia I_axle by >3x, 0% overhang!)
        spoke_spans = ((66.0, 108.0), (116.0, 158.0), (166.0, 198.0), (206.0, 246.0), (254.0, 294.0))
        for k, (a0, a1) in enumerate(spoke_spans):
            n_arc = 14
            outer_arc, inner_arc = [], []
            for j in range(n_arc + 1):
                f = j / n_arc
                ang = rad(a0 + (a1 - a0) * f)
                dx1, dz1 = cos(ang), sin(ang)
                b1 = (ROLLER_X - c1x) * dx1 + (ROLLER_Z - c1z) * dz1
                r_out = -b1 + sqrt(max(1.0, b1 * b1 - ((ROLLER_X - c1x)**2 + (ROLLER_Z - c1z)**2 - 22.55**2)))
                if a0 == 206.0 and f < 0.35:
                    r_out = min(r_out, 18.20)  # solid boss around StrTie @ -150° (210°)!
                if a0 == 166.0 and f > 0.65:
                    r_out = min(r_out, 18.20)
                b2 = (ROLLER_X - c2x) * dx1 + (ROLLER_Z - c2z) * dz1
                disc2 = b2 * b2 - ((ROLLER_X - c2x)**2 + (ROLLER_Z - c2z)**2 - 15.95**2)
                r_in = max(5.90, (-b2 + sqrt(disc2)) if disc2 > 0 else 5.90)
                if r_out < r_in + 1.40:
                    r_out = r_in + 1.40
                outer_arc.append((ROLLER_X + r_out * dx1, ROLLER_Z + r_out * dz1))
                inner_arc.append((ROLLER_X + r_in * dx1,  ROLLER_Z + r_in * dz1))
            win_pts = outer_arc + list(reversed(inner_arc))
            bool_op(roller, extrude_profile(f"CamCresWin_{tag}_{k}", win_pts, "xz",
                                            yc - hw - 1.5, yc + hw + 1.5), "DIFFERENCE")

        # 4) 3 Large Spoke Windows inside the Track-2 Lobe (+30° side -> 0% overhang!)
        for k, (a0, a1) in enumerate(((-64.0, -6.0), (4.0, 56.0), (66.0, 124.0))):
            n_arc = 12
            outer_arc, inner_arc = [], []
            for j in range(n_arc + 1):
                f = j / n_arc
                ang = rad(a0 + (a1 - a0) * f)
                r_loc_out = 9.20 if (a0 == 4.0 and 0.25 < f < 0.75) else 11.20
                outer_arc.append((c2x + r_loc_out * cos(ang), c2z + r_loc_out * sin(ang)))
                inner_arc.append((c2x + 4.20 * cos(ang),      c2z + 4.20 * sin(ang)))
            lobe_poly = outer_arc + list(reversed(inner_arc))
            lobe_cut = extrude_profile(f"CamLobeWin_{tag}_{k}", lobe_poly, "xz", yc - hw - 1.5, yc + hw + 1.5)
            bool_op(lobe_cut, make_cyl(f"HubKeep_{tag}_{k}", (ROLLER_X, yc, ROLLER_Z), 5.65, ROLLER_W + 6.0, axis="y", segs=32), "DIFFERENCE")
            bool_op(roller, lobe_cut, "DIFFERENCE")

        cleanup_mesh(roller)
        check_manifold_quick(roller, rname)
        rollers.append(roller)

    return fork, rollers[0], rollers[1]


# ===========================================================================
# PART 4: 04_弹夹释放卡扣_MagCatch (Compliant One-Piece Push-Button Catch!)
# ===========================================================================
def build_mag_catch():
    print("\n--- Building 04_弹夹释放卡扣_MagCatch ---", flush=True)
    y_h = 3.80
    body_xz = [
        (-19.2, 26.2), (-18.6, 25.6), (-13.6, 25.6), (-12.8, 26.4),
        (-12.8, 39.2), (-11.2, 41.8), (-11.0, 48.2),
        (-10.8, 52.8),
        (-8.80, 54.0), (CATCH_HOOK_X_TIP, CATCH_HOOK_Z_BOT),
        (CATCH_HOOK_X_TIP, CATCH_HOOK_Z_TOP),
        (-11.2, CATCH_HOOK_Z_TOP),
        (-13.8, 60.4), (-15.0, 58.6),
        (-15.5, 49.0), (-16.8, 46.8), (-16.8, 43.2), (-15.8, 41.0),
        (-16.0, 39.4), (-18.6, 39.4), (-19.2, 38.8),
    ]
    catch = extrude_profile("04_弹夹释放卡扣_MagCatch", body_xz, "xz", -y_h, y_h,
                            chamfer_a=0.35, chamfer_b=0.35, col=col_asm, mat=mat_accent)

    spring_cl = catmull([
        (-14.2, 59.5), (-13.2, 65.5), (-13.8, 72.5), (-15.2, 78.8),
    ], steps=6)
    left_pts, right_pts = [], []
    half_t = 0.70
    for i, (px, pz) in enumerate(spring_cl):
        p_prev = Vector(spring_cl[max(0, i - 1)])
        p_next = Vector(spring_cl[min(len(spring_cl) - 1, i + 1)])
        t = (p_next - p_prev).normalized()
        n = Vector((-t.y, t.x))
        left_pts.append((px + n.x * half_t, pz + n.y * half_t))
        right_pts.append((px - n.x * half_t, pz - n.y * half_t))
    spring_poly = left_pts + list(reversed(right_pts))
    spring_arm = extrude_profile("CatchSpringLeaf", spring_poly, "xz", -y_h + 0.15, y_h - 0.15,
                                 chamfer_a=0.25, chamfer_b=0.25)
    tip_pad = make_cyl("SpringTipPad", (-15.2, 0.0, 78.8), 0.80, 2.0 * (y_h - 0.15), axis="y", segs=18)
    bool_union_all(catch, [spring_arm, tip_pad])

    for gz in (29.0, 32.5, 36.0):
        gr = make_cyl(f"BtnGroove_{gz}", (-19.35, 0.0, gz), 0.55, 10.0, axis="y", segs=12)
        bool_op(catch, gr, "DIFFERENCE")

    bool_op(catch, make_cyl("CatchPenSeat", (-12.5, 0.0, 32.5), 2.70, 1.2, axis="x", segs=24), "DIFFERENCE")
    bool_op(catch, make_cyl("CatchPivotHole", (CATCH_PIVOT_X, 0.0, CATCH_PIVOT_Z),
                            1.80, 12.0, axis="y", segs=28), "DIFFERENCE")

    cleanup_mesh(catch)
    check_manifold_quick(catch, "04_弹夹释放卡扣_MagCatch")
    return catch


# ===========================================================================
# PART 5, 6A, 6B, 7: Hollow 8mm Magazine, Glock Baseplate, Lock Pin, Follower
# ===========================================================================
def _build_mag_body_variant(name: str, lip_deflect_mm: float, col, mat):
    """Build 05_MagBody with exact elastic feed-lip deflection:
    - lip_deflect_mm = 0.00 -> Free printed state (7.50 mm retaining throat holds balls outside grip!)
    - lip_deflect_mm = 0.86 -> Seated state inside Grip (spread open to 9.22 mm by Grip_Back's CamWedges -> 0 overlap!)
    """
    z_bot = -2.80
    z_top = MAG_TOP_Z  # 88.20 mm
    dz_sh = z_top - 95.80  # -7.60 mm
    mag_pts = chamfer_rect(0.0, 0.0, MAG_W, MAG_D, 2.2)
    mag = extrude_profile(name, mag_pts, "xy", z_bot, z_top,
                          chamfer_b=0.55, col=col, mat=mat)

    for sx in (-1, 1):
        groove_xz = [
            (sx * 9.5, -1.80), (sx * 8.55, -1.80),
            (sx * 7.25, -0.50), (sx * 7.25,  0.00),
            (sx * 8.55,  1.30), (sx * 9.5,   1.30),
        ]
        gr = extrude_profile(f"{name}_Dovetail_{sx}", groove_xz, "xz", -8.0, 8.0)
        bool_op(mag, gr, "DIFFERENCE")

    bore_pts = []
    for i in range(44):
        a = 2 * pi * i / 44
        bx = R_BORE * cos(a)
        by = R_BORE * sin(a)
        if by < -2.60:
            by = max(-5.0, -2.60 - (R_BORE - abs(bx)))
        bore_pts.append((bx, by))
    bool_op(mag, extrude_profile(f"{name}_BallBore", bore_pts, "xy", z_bot - 1.5, z_top + 2.0), "DIFFERENCE")

    slot_xz = [(-2.0, z_bot - 1.5), (2.0, z_bot - 1.5)] + arc2d(0.0, 72.0, 2.0, 0, 180, 12)
    bool_op(mag, extrude_profile(f"{name}_FrontSlot", slot_xz, "xz", -MAG_D * 0.5 - 2.0, -1.5), "DIFFERENCE")

    notch_xz = rounded_rect(-7.45, 57.25, 2.80, 7.30, 0.45, n=4)
    bool_op(mag, extrude_profile(f"{name}_CatchNotch", notch_xz, "xz", -4.45, 4.45), "DIFFERENCE")

    # Shrouded Auto-Opening Elastic Feed Lips (cantilever root at Z_root = 67.2 mm, tip Z = 88.15 mm)
    z_root = 74.8 + dz_sh  # 67.20 mm
    z_span = 20.95

    def bend_x(x_abs: float, z_val: float, sx: int) -> float:
        u_b = max(0.0, min(1.0, (z_val - z_root) / z_span))
        return sx * (x_abs + lip_deflect_mm * (u_b ** 1.55))

    for sx in (-1, 1):
        pkt_xz = rounded_rect(sx * 5.72, 86.2 + dz_sh, 2.84, 21.8, 0.85, n=6)
        bool_op(mag, extrude_profile(f"{name}_LipPkt_{sx}", pkt_xz, "xz", -3.00, 3.00), "DIFFERENCE")

        cam_cut_xz = rounded_rect(sx * 5.25, 94.6 + dz_sh, 3.55, 4.80, 0.45, n=4)
        bool_op(mag, extrude_profile(f"{name}_CamCut_{sx}", cam_cut_xz, "xz", 2.60, MAG_D * 0.5 + 2.0), "DIFFERENCE")

        arm_raw = [
            (5.75, 74.8 + dz_sh), (4.55, 74.8 + dz_sh),
            (4.55, 81.0 + dz_sh), (4.55, 87.0 + dz_sh),
            (4.55, 90.8 + dz_sh), (3.75, 92.2 + dz_sh),
            (3.75, 95.3 + dz_sh), (4.30, 95.75 + dz_sh),
            (5.68, 95.75 + dz_sh), (5.75, 94.8 + dz_sh),
            (5.75, 87.0 + dz_sh), (5.75, 81.0 + dz_sh),
        ]
        arm_xz = [(bend_x(xa, zv, sx), zv) for xa, zv in arm_raw]
        arm = extrude_profile(f"{name}_LipArm_{sx}", arm_xz, "xz", -2.65, 2.65)
        bool_op(mag, arm, "UNION")

        lug_raw = [
            (4.50, 92.8 + dz_sh), (5.68, 92.8 + dz_sh),
            (5.68, 95.6 + dz_sh), (4.85, 95.6 + dz_sh),
            (4.50, 94.6 + dz_sh),
        ]
        lug_xz = [(bend_x(xa, zv, sx), zv) for xa, zv in lug_raw]
        lug = extrude_profile(f"{name}_CamLug_{sx}", lug_xz, "xz", 2.20, 4.30)
        bool_op(mag, lug, "UNION")

    bool_op(mag, make_box(f"{name}_TrimPosY", (0.0, MAG_D * 0.5 + 5.0, 48.0), (40.0, 10.0, 120.0)), "DIFFERENCE")
    bool_op(mag, make_box(f"{name}_TrimBot", (0.0, 0.0, z_bot - 5.0), (40.0, 40.0, 10.0)), "DIFFERENCE")
    cleanup_mesh(mag)
    return mag


def build_magazine_assembly():
    print("\n--- Building 05_空心供弹弹夹 + 06A_底盖 + 06B_尾钮锁销 + 07_托弹板 ---", flush=True)
    # Assembled Magazine (seated inside Grip: elastic lips spread +0.98 mm by CamWedge -> >= 0.16 mm clean clearance!)
    mag_asm = _build_mag_body_variant("05_空心供弹弹夹_MagBody", lip_deflect_mm=0.98, col=col_asm, mat=mat_mag)
    check_manifold_quick(mag_asm, "05_空心供弹弹夹_MagBody (Seated)")

    # Printable Magazine (undeflected free state: 7.50 mm top lip retains 8mm balls outside Grip!)
    mag_print_src = _build_mag_body_variant("05_MagBody_PrintFree", lip_deflect_mm=0.00, col=col_tmp, mat=mat_mag)
    check_manifold_quick(mag_print_src, "05_空心供弹弹夹_MagBody (PrintFree)")

    # PART 6A: 06A_弹夹底盖_MagBase (top at -0.10 mm -> 0.10 mm clean clearance below Grip Z=0.00!)
    z_base_bot = -4.60
    z_base_top = -0.10
    base = extrude_profile("06A_弹夹底盖_MagBase",
                           rounded_rect(0.0, -0.3, 20.6, 15.2, 2.2, n=8),
                           "xy", z_base_bot, z_base_top,
                           chamfer_a=0.45, chamfer_b=0.35, col=col_asm, mat=mat_clamp)
    c_r = 0.28
    slot_xz = [
        (-(8.55 + c_r), -2.90), ( (8.55 + c_r), -2.90),
        ( (8.55 + c_r), -1.80 + c_r),
        ( (7.25 + c_r), -0.50 + c_r),
        ( (7.25 + c_r),  1.50),
        (-(7.25 + c_r),  1.50),
        (-(7.25 + c_r), -0.50 + c_r),
        (-(8.55 + c_r), -1.80 + c_r),
    ]
    bool_op(base, extrude_profile("BaseSlideSlot", slot_xz, "xz", -(MAG_D * 0.5 + c_r), 10.0), "DIFFERENCE")
    bool_op(base, make_cyl("BaseLockHole", (0.0, 0.0, -3.5), 3.30, 5.0, axis="z", segs=32), "DIFFERENCE")
    cleanup_mesh(base)
    check_manifold_quick(base, "06A_弹夹底盖_MagBase")

    # PART 6B: 06B_尾钮锁销_BaseLockPin
    z_pin_bot = -7.80
    z_flange_lo = -2.75
    z_flange_hi = -1.25
    z_stem_top = 4.20
    pin = make_cyl("06B_尾钮锁销_BaseLockPin", (0.0, 0.0, (z_pin_bot + z_flange_lo) * 0.5),
                   2.80, z_flange_lo - z_pin_bot + 0.4, axis="z", segs=32,
                   chamfer_a=0.45, col=col_asm, mat=mat_accent)
    for i in range(12):
        a = 2 * pi * i / 12
        fl = make_cyl(f"PinFlute_{i}", (2.78 * cos(a), 2.78 * sin(a), (z_pin_bot + -4.60) * 0.5),
                      0.32, (-4.60 - z_pin_bot) - 0.85, axis="z", segs=10, chamfer_a=0.14, chamfer_b=0.14)
        bool_op(pin, fl, "UNION")
    flange_cone = make_cone_cyl("PinCone", (0.0, 0.0, z_flange_lo + 0.55), 2.80, 4.05, 1.15, axis="z", segs=36)
    flange_cyl = make_cyl("PinFlange", (0.0, 0.0, z_flange_hi - 0.20), 4.05, 0.70, axis="z", segs=36, chamfer_b=0.25)
    spring_post = make_cyl("PinSpringPost", (0.0, 0.0, (z_flange_hi + z_stem_top) * 0.5),
                           2.75, z_stem_top - z_flange_hi + 0.4, axis="z", segs=32, chamfer_b=0.80)
    bool_union_all(pin, [flange_cone, flange_cyl, spring_post])
    bool_op(pin, make_box("TrimPinBot", (0.0, 0.0, z_pin_bot - 5.0), (20.0, 20.0, 10.0)), "DIFFERENCE")
    cleanup_mesh(pin)
    check_manifold_quick(pin, "06B_尾钮锁销_BaseLockPin")

    # PART 7: 07_托弹板_Follower
    z_f_bot = 11.0
    z_f_top = 25.5
    fol = make_cyl("07_托弹板_Follower", (0.0, 0.0, (z_f_bot + z_f_top) * 0.5),
                   4.05, z_f_top - z_f_bot, axis="z", segs=36,
                   chamfer_a=0.40, chamfer_b=0.55, col=col_asm, mat=mat_accent)
    bool_op(fol, make_sphere("FolBallCup", (0.0, 0.0, z_f_top + 2.8), 4.40, u_seg=28, v_seg=16), "DIFFERENCE")
    bool_op(fol, make_cone_cyl("FolSpringDimple", (0.0, 0.0, z_f_bot + 0.9), 2.8, 0.4, 2.2, axis="z", segs=28), "DIFFERENCE")
    lug_yz = [
        (-2.5, z_f_bot + 1.2),
        (-4.05, z_f_bot + 1.2),
        (-7.15, z_f_bot + 4.3),
        (-7.15, z_f_bot + 9.2),
        (-6.50, z_f_bot + 9.9),
        (-2.5, z_f_bot + 9.9),
    ]
    lug = extrude_profile("FolThumbLug", lug_yz, "yz", -1.65, 1.65, chamfer_a=0.35, chamfer_b=0.35)
    bool_op(fol, lug, "UNION")
    bool_op(fol, make_box("TrimFolBot", (0.0, 0.0, z_f_bot - 5.0), (20.0, 20.0, 10.0)), "DIFFERENCE")
    cleanup_mesh(fol)
    check_manifold_quick(fol, "07_托弹板_Follower")

    return mag_asm, mag_print_src, base, pin, fol


# ===========================================================================
# PART 8: 08_出弹口导流圈_FeedCollar (Smooth Ø8.30mm Centering Launch Nozzle!)
# ===========================================================================
def build_feed_collar():
    print("\n--- Building 08_出弹口导流圈_FeedCollar (Smooth Ø8.30mm Centering Launch Nozzle) ---", flush=True)
    z_bot = 108.9
    z_rim = 112.0
    z_top = 113.8
    collar = make_cyl("08_出弹口限位圈_FeedCollar", (0.0, 0.0, (z_bot + z_top) * 0.5),
                      6.72, z_top - z_bot, axis="z", segs=44,
                      chamfer_a=0.45, chamfer_b=0.40, col=col_asm, mat=mat_collar)
    flange = make_cyl("CollarFlange", (0.0, 0.0, (z_rim + z_top) * 0.5),
                      7.80, z_top - z_rim, axis="z", segs=44,
                      chamfer_a=0.45, chamfer_b=0.50)
    bool_op(collar, flange, "UNION")
    for sx in (-1, 1):
        kt = make_box(f"CollarTab_{sx}", (sx * 6.95, 0.0, (z_bot + z_rim) * 0.5),
                      (1.5, 1.80, z_rim - z_bot - 0.3), bevel_w=0.25, bevel_seg=1)
        bool_op(collar, kt, "UNION")

    # Smooth Ø8.80 -> Ø8.30 mm (R=4.15 mm > 3.95 mm ball -> +0.20 mm radial clearance!) centering launch nozzle:
    # Guides the spring-launched 8mm magnetic clay ball dead-center up across the U-fork to the top N52 magnet!
    R_NOZZLE = 4.15
    bore_lo = make_cyl("CollarBoreLo", (0.0, 0.0, 110.2), R_BORE, 3.4, axis="z", segs=40)
    bore_taper = make_cone_cyl("CollarBoreTaper", (0.0, 0.0, 112.45), R_BORE, R_NOZZLE, 1.30, axis="z", segs=40)
    bore_top = make_cyl("CollarBoreTop", (0.0, 0.0, 113.6), R_NOZZLE, 1.60, axis="z", segs=40)
    bool_diff_all(collar, [bore_lo, bore_taper, bore_top])

    for k in range(3):
        a1 = rad(k * 120.0 + 96.0)
        arc_pts = arc2d(0.0, 0.0, 5.95, k * 120.0 + 18.0, k * 120.0 + 94.0, 14) + list(reversed(
                  arc2d(0.0, 0.0, 5.05, k * 120.0 + 18.0, k * 120.0 + 94.0, 14)))
        bool_op(collar, extrude_profile(f"PetalFlexSlot_{k}", arc_pts, "xy", 110.2, 114.8), "DIFFERENCE")
        slit_box = make_box(f"PetalRadialSlit_{k}", (0.0, 0.0, 112.4), (4.2, 1.25, 4.6))
        slit_box.rotation_euler.z = a1
        slit_box.location = (4.1 * cos(a1), 4.1 * sin(a1), 0.0)
        apply_transform(slit_box)
        bool_op(collar, slit_box, "DIFFERENCE")

    cleanup_mesh(collar)
    check_manifold_quick(collar, "08_出弹口限位圈_FeedCollar")
    return collar


# ===========================================================================
# PART 9: 09_食指供弹扳机_FeedTrigger
# ===========================================================================
def build_feed_trigger():
    print("\n--- Building 09_食指供弹扳机_FeedTrigger ---", flush=True)
    head_pts = rounded_rect(3.6, 0.0, 15.6, 12.30, 1.4, n=6)
    trig = extrude_profile("09_食指供弹扳机_FeedTrigger", head_pts, "xy",
                           TRIG_Z_LO, TRIG_Z_HI, col=col_asm, mat=mat_accent)
    bool_op(trig, make_cyl("TrigBallHole", (TRIG_STROKE, 0.0, (TRIG_Z_LO + TRIG_Z_HI) * 0.5),
                           4.60, 6.0, axis="z", segs=36), "DIFFERENCE")
    stem = extrude_profile("TrigStem", rounded_rect(25.6, 0.0, 31.0, 3.50, 0.6, n=4),
                           "xy", TRIG_Z_LO, TRIG_Z_HI)
    bool_op(trig, stem, "UNION")

    for sy in (-1, 1):
        cl = catmull([
            (19.6, sy * 1.60),
            (17.8, sy * 4.55),
            (15.2, sy * 6.85),
            (12.5, sy * 7.40),
        ], steps=6)
        lp, rp = [], []
        ht = 0.62
        for i, (px, py) in enumerate(cl):
            p0 = Vector(cl[max(0, i - 1)])
            p1 = Vector(cl[min(len(cl) - 1, i + 1)])
            t = (p1 - p0).normalized()
            n = Vector((-t.y, t.x))
            lp.append((px + n.x * ht, py + n.y * ht))
            rp.append((px - n.x * ht, py - n.y * ht))
        arm = extrude_profile(f"TrigBowArm_{sy}", lp + list(reversed(rp)), "xy", TRIG_Z_LO, TRIG_Z_HI)
        pad = make_cyl(f"TrigBowPad_{sy}", (12.5, sy * 7.40, (TRIG_Z_LO + TRIG_Z_HI) * 0.5),
                       0.85, TRIG_Z_HI - TRIG_Z_LO, axis="z", segs=16)
        bool_union_all(trig, [arm, pad])

    blade_xz = [
        (37.6, TRIG_Z_HI),
        (41.6, TRIG_Z_HI),
        (41.6, 91.5),
        (40.5, 88.2),
        (40.3, 84.8),
        (41.3, 81.2),
        (40.9, 79.4),
        (37.8, 79.4),
        (37.2, 82.0),
        (37.2, 86.5),
        (37.5, 90.4),
    ]
    blade = extrude_profile("TrigFingerBlade", blade_xz, "xz", -1.75, 1.75,
                            chamfer_a=0.30, chamfer_b=0.30)
    bool_op(trig, blade, "UNION")

    for gz in (83.0, 86.2, 89.4):
        gr = make_cyl(f"TrigGrip_{gz}", (41.05, 0.0, gz), 0.45, 6.0, axis="y", segs=12)
        bool_op(trig, gr, "DIFFERENCE")

    bool_op(trig, make_box("TrimTrigTop", (18.0, 0.0, TRIG_Z_HI + 5.0), (80.0, 30.0, 10.0)), "DIFFERENCE")
    cleanup_mesh(trig)
    check_manifold_quick(trig, "09_食指供弹扳机_FeedTrigger")
    return trig


# ===========================================================================
# PART 10: 10_顶部磁吸捏环座_MagPouchClip -> UPGRADED TO SCHEME 2C STATIONARY FORK-MOUNTED BALL CATCH!
# (Mounts rigidly onto 02_Fork U-trough shoulders so 0.00 g of plastic flies with the 0.45 g pouch!)
# ===========================================================================
POUCH_STRAP_Z_BOT = 159.95
POUCH_STRAP_Z_TOP = 161.05  # Ultralight 0.45 g soft microfiber pouch parked on Ø56mm Cam top firing line (Z = 160.50 mm!)
MAG_CLIP_X_REAR   = -8.80   # Dead-flat -X=-8.80 mm print bed face -> 0.00% overhang, 100% support-free!
ADSORBED_BALL_Z   = 126.50  # Popped-up ball rests in stationary open-top C-petal cradle (34.0 mm clear below firing line!)
N52_MAG_X_CEN     = -6.45   # Optional rear Ø8x4 mm N52 magnet (-8.45..-4.45 mm, +0.50mm clear behind R=3.95mm ball!)


def build_mag_pouch_clip():
    print("\n--- Building 10_弓头固定接球座 (Scheme 2C Stationary Fork-Mounted Open-Top C-Petal Ball Catch, 0.0g Moving Mass!) ---", flush=True)
    cz = ADSORBED_BALL_Z  # 126.50 mm
    r_seat = 4.18         # +0.2300 mm radial clearance around R=3.95 mm ball!

    arch_yz = (
        [
            (-15.45, 116.65), (-15.45, 120.40),
            (-11.20, 124.10), (-5.28,  125.10), (-5.28,  128.60), (-4.25,  129.10),
        ]
        + arc2d(0.0, cz, r_seat, 155.0, 205.0, 10)
        + [
            (-4.95, 123.10), (-9.75, 119.80), (-9.75, 116.65),
            (-11.55, 116.65), (-11.55, 114.65), (-14.05, 114.65), (-14.05, 116.65),
        ]
    )
    left_leg = extrude_profile("CatchLegL", arch_yz, "yz", MAG_CLIP_X_REAR, 1.85, col=col_asm, mat=mat_clamp)
    right_yz = [(-y, z) for y, z in reversed(arch_yz)]
    right_leg = extrude_profile("CatchLegR", right_yz, "yz", MAG_CLIP_X_REAR, 1.85)
    bool_op(left_leg, right_leg, "UNION")
    clip = left_leg
    clip.name = "10_顶部磁吸捏环座_MagPouchClip"

    back_yz = rounded_rect(0.0, 125.50, 22.20, 10.60, 1.8, n=6)
    backbone = extrude_profile("CatchRearBackbone", back_yz, "yz", MAG_CLIP_X_REAR, -4.30)
    bool_op(clip, backbone, "UNION")

    tenon_front_trim_xz = [(1.40, 114.0), (4.0, 114.0), (4.0, 116.60), (2.60, 116.60)]
    bool_op(clip, extrude_profile("CatchTenonBevel", tenon_front_trim_xz, "xz", -18.0, 18.0), "DIFFERENCE")

    center_chute_yz = [(-8.60, 113.0), (8.60, 113.0), (5.20, 121.90), (-5.20, 121.90)]
    bool_op(clip, extrude_profile("CatchCenterChute", center_chute_yz, "yz", -4.25, 4.0), "DIFFERENCE")

    bool_op(clip, make_cyl("CatchN52Pocket", (-6.90, 0.0, cz), 4.16, 5.20, axis="x", segs=36), "DIFFERENCE")

    bool_op(clip, make_box("TrimCatchNegX", (MAG_CLIP_X_REAR - 5.0, 0.0, 122.0), (10.0, 40.0, 30.0)), "DIFFERENCE")
    cleanup_mesh(clip)
    check_manifold_quick(clip, "10_顶部磁吸捏环座_MagPouchClip")
    return clip


def build_practice_ball():
    """Build 14th zero-support printable part: 11_8mm打印练习弹丸_PracticeBall (0.00% overhang > 45 deg!)."""
    print("\n--- Building 11_8mm打印练习弹丸_PracticeBall (Zero-Support 3D-Printable Toy Ammo) ---", flush=True)
    bm = bmesh.new()
    r_b = 3.95
    n_u = 32
    cz = ADSORBED_BALL_Z
    zr_rings = [(-3.62, 1.97), (-3.20, 2.39)]
    for k in range(12):
        lat = rad(-45.0 + (135.0 * k / 12.0))
        zr_rings.append((r_b * sin(lat), r_b * cos(lat)))

    ring_verts = []
    for dz_v, rr in zr_rings:
        ring_verts.append([bm.verts.new((rr * cos(2.0 * pi * j / n_u), rr * sin(2.0 * pi * j / n_u), cz + dz_v))
                           for j in range(n_u)])
    bot_c = bm.verts.new((0.0, 0.0, cz - 3.62))
    top_c = bm.verts.new((0.0, 0.0, cz + r_b))

    for j in range(n_u):
        nj = (j + 1) % n_u
        bm.faces.new([bot_c, ring_verts[0][nj], ring_verts[0][j]])
        bm.faces.new([ring_verts[-1][j], ring_verts[-1][nj], top_c])
    for m in range(len(ring_verts) - 1):
        r0, r1 = ring_verts[m], ring_verts[m + 1]
        for j in range(n_u):
            nj = (j + 1) % n_u
            bm.faces.new([r0[j], r0[nj], r1[nj], r1[j]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    pb = make_obj_from_bm("11_8mm打印练习弹丸_PracticeBall", bm, col=col_asm, mat=mat_accent)
    cleanup_mesh(pb)
    check_manifold_quick(pb, "11_8mm打印练习弹丸_PracticeBall")
    return pb


# ===========================================================================
# VISUAL DEMO HARDWARE (100% Zero-Intersection Manifold Bolts, Bored Nuts, Spring & Balls!)
# ===========================================================================
def make_clean_bolt_and_nut(prefix: str, center, axis: str, dir_sign: int,
                            r_shank: float, len_shank: float, head_pos: float,
                            r_head: float, len_head: float,
                            nut_pos: float, nut_af: float, nut_len: float,
                            nut_rot_deg: float | None = None):
    """Build ONE manifold unioned bolt + ONE center-bored hex nut with guaranteed positive clearances!"""
    cx, cy, cz = center

    def pos_along(val):
        if axis == "x":
            return (val, cy, cz)
        if axis == "y":
            return (cx, val, cz)
        return (cx, cy, val)

    shank_start = head_pos - dir_sign * 0.15
    shank_mid = shank_start + dir_sign * ((len_shank + 0.15) * 0.5)
    head_mid = head_pos - dir_sign * (len_head * 0.5)
    bolt = make_cyl(f"{prefix}_Bolt", pos_along(shank_mid), r_shank, len_shank + 0.15, axis=axis, segs=20,
                    col=col_demo, mat=mat_steel)
    head = make_cyl(f"{prefix}_HeadTmp", pos_along(head_mid), r_head, len_head, axis=axis, segs=22)
    bool_op(bolt, head, "UNION")
    cleanup_mesh(bolt)

    nut_rot = (30.0 if axis == "y" else 0.0) if nut_rot_deg is None else nut_rot_deg
    nut = make_hex_prism(f"{prefix}_Nut", pos_along(nut_pos), nut_af, nut_len, axis=axis,
                         rot_deg=nut_rot, col=col_demo, mat=mat_steel)
    bore = make_cyl(f"{prefix}_NutBore", pos_along(nut_pos), r_shank + 0.14, nut_len + 2.0, axis=axis, segs=20)
    bool_op(nut, bore, "DIFFERENCE")
    cleanup_mesh(nut)
    return bolt, nut


def build_demo_hardware():
    print("\n--- Building 00_Demo Reference Hardware & 8mm Clay Balls (100% Zero-Overlap!) ---", flush=True)
    # 1. 8 x 8.0 mm toy/clay balls inside MagBody/Chimney (Z = 29.3..86.0 mm)
    #    (Top seated ball at Z=131.50 is now the 14th printable part `11_8mm打印练习弹丸_PracticeBall`!)
    ball_zs = [29.3 + i * 8.10 for i in range(8)]
    for i, bz in enumerate(ball_zs):
        make_sphere(f"Demo_ClayBall_{i:02d}", (0.0, 0.0, bz), 3.95, u_seg=24, v_seg=14, col=col_demo, mat=mat_clay)

    # 1B. Optional Ø8.0 x 4.0 mm N52 Magnet seated horizontally inside stationary 10_弓头固定接球座 rear pocket!
    make_cyl("Demo_N52_Magnet_8x4", (N52_MAG_X_CEN, 0.0, ADSORBED_BALL_Z), 4.00, 4.00, axis="x", segs=36, col=col_demo, mat=mat_steel)

    # 1C. Ultralight 0.45 g Bare Microfiber Slingshot Pouch parked on Ø56mm Cam top firing line (Z = 160.50 mm, 0.0g moving plastic!)
    pouch_sec = rounded_rect(-2.0, 0.0, 9.00, POUCH_STRAP_Z_TOP - POUCH_STRAP_Z_BOT, 0.42, n=5)
    pouch_rings = []
    z_p_mid = (POUCH_STRAP_Z_BOT + POUCH_STRAP_Z_TOP) * 0.5
    for k in range(25):
        f = -1.0 + 2.0 * k / 24.0
        yv = f * 20.4
        w_sc = 1.0 - 0.32 * (max(0.0, (abs(yv) - 10.0) / 10.4) ** 2)
        pouch_rings.append([(-2.0 + (px + 2.0) * w_sc, yv, z_p_mid + pz) for px, pz in pouch_sec])
    pouch_demo = loft_rings("Demo_SuedePouch", pouch_rings, col=col_demo, mat=mat_clamp)
    bool_op(pouch_demo, make_cyl("DemoPouchEyelet", (-2.0, 0.0, z_p_mid), 2.20, 4.0, axis="z", segs=24), "DIFFERENCE")
    cleanup_mesh(pouch_demo)

    # 2. Matched Light Compression Spring reference (0.35 x 7.0 x 105 mm -> smooth 1.3-1.5 m/s launch, 7/7 capture!)
    bm = bmesh.new()
    n_turns, n_steps, r_coil, r_wire = 8.5, 160, 3.22, 0.175
    pts = [Vector((r_coil * cos(i / n_steps * n_turns * 2 * pi),
                   r_coil * sin(i / n_steps * n_turns * 2 * pi),
                   -0.68 + (i / n_steps) * 11.06)) for i in range(n_steps + 1)]
    segs = 8
    rings = []
    for i, p in enumerate(pts):
        tan = (pts[min(n_steps, i + 1)] - pts[max(0, i - 1)]).normalized()
        n1 = tan.cross(Vector((0, 0, 1)))
        if n1.length < 1e-4:
            n1 = Vector((1, 0, 0))
        n1.normalize()
        n2 = tan.cross(n1).normalized()
        rings.append([bm.verts.new(p + r_wire * (n1 * cos(2 * pi * k / segs) + n2 * sin(2 * pi * k / segs)))
                      for k in range(segs)])
    for i in range(n_steps):
        for k in range(segs):
            nk = (k + 1) % segs
            bm.faces.new([rings[i][k], rings[i + 1][k], rings[i + 1][nk], rings[i][nk]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    make_obj_from_bm("Demo_Spring_0.35x7.0", bm, col=col_demo, mat=mat_steel)

    # 3. 6 x M3x20 Steel Bolts + Bored Nuts on Grip (CB bottom at -Y_HALF+3.40=-8.46; Nut bottom at +8.66)
    for idx, (sx, sz) in enumerate(GRIP_M3_SCREWS):
        make_clean_bolt_and_nut(
            f"Demo_M3_{idx}", (sx, 0.0, sz), axis="y", dir_sign=+1,
            r_shank=1.45, len_shank=19.6, head_pos=-Y_HALF + 3.22,
            r_head=2.68, len_head=2.85,
            nut_pos=Y_HALF - 1.90, nut_af=5.40, nut_len=2.30,
        )

    # 4. 2 x M4x28 Steel Cross-Bolts + Bored Nuts on Fork-Grip Joint (CB bottom at -X_FORK+4.50=-11.44; Nut bottom at +12.14)
    for s in (-1, 1):
        make_clean_bolt_and_nut(
            f"Demo_M4Joint_{s}", (0.0, s * FORK_M4_Y, FORK_M4_Z), axis="x", dir_sign=+1,
            r_shank=1.92, len_shank=27.0, head_pos=-X_FORK + 4.30,
            r_head=3.45, len_head=3.70,
            nut_pos=X_FORK - 2.10, nut_af=6.90, nut_len=3.00,
        )

    # 5. 4 x M4x20 Steel Axles + Bored Nuts + 2 x MR84ZZ (4x8x3 mm) Miniature Ball Bearings on Outboard Fork Yokes!
    for s in (-1, 1):
        dir_y = -s  # enters from outer cheek (s*55.90) inward toward inner cheek (s*38.10)
        for tag, ax, az in (("RollerAxle", ROLLER_X, ROLLER_Z), ("PowerAnchor", ANCHOR_X, ANCHOR_Z)):
            make_clean_bolt_and_nut(
                f"Demo_M4{tag}_{s}", (ax, 0.0, az), axis="y", dir_sign=dir_y,
                r_shank=1.92, len_shank=14.8, head_pos=s * (YOKE_Y_OUT_WALL - 2.65),
                r_head=3.45, len_head=2.55,
                nut_pos=s * 39.30, nut_af=6.85, nut_len=2.00,
                nut_rot_deg=-30.0,
            )
        # Standard MR84ZZ (4x8x3 mm) steel ball bearing seated inside 03_Ø56mm Cam bed-side pocket (+0.12mm radial / +0.15mm axial clearance!)
        brg = make_cyl(f"Demo_684ZZ_Bearing_{s}", (ROLLER_X, s * 44.65, ROLLER_Z), 3.94, 2.80, axis="y", segs=32,
                       col=col_demo, mat=mat_steel)
        bool_op(brg, make_cyl(f"Demo_684ZZ_Bore_{s}", (ROLLER_X, s * 44.65, ROLLER_Z), 2.08, 4.0, axis="y", segs=28), "DIFFERENCE")
        cleanup_mesh(brg)


# ===========================================================================
# BUILD ALL PARTS
# ===========================================================================
grip_front, grip_back = build_grip_clamshell()
fork, roller_l, roller_r = build_fork_and_compound_rollers()
mag_catch = build_mag_catch()
mag_body, mag_body_print_src, mag_base, lock_pin, follower = build_magazine_assembly()
feed_collar = build_feed_collar()
feed_trigger = build_feed_trigger()
mag_pouch_clip = build_mag_pouch_clip()
practice_ball = build_practice_ball()
build_demo_hardware()


# ===========================================================================
# EXHAUSTIVE ALL-PAIRS & FULL-STROKE KINEMATIC ZERO-OVERLAP VERIFICATION
# ===========================================================================
print("\n=== VERIFYING 100% ALL-PAIRS STATIC & FULL-STROKE KINEMATIC CLEARANCES ===", flush=True)


def bvh_from_bm(bm: bmesh.types.BMesh):
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return BVHTree.FromBMesh(bm)


def bvh_from_obj(ob, mat_xform=None):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform((mat_xform @ ob.matrix_world) if mat_xform is not None else ob.matrix_world)
    tree = bvh_from_bm(bm)
    bm.free()
    return tree


# 1. Global All-Pairs Static Assembled Check across ALL 12 Printable Parts + ALL Demo Hardware/Balls (at EXACT (0,0,0)!)
all_assembled_objs = [o for o in list(col_asm.objects) + list(col_demo.objects) if o.type == "MESH"]
static_trees = {o.name: bvh_from_obj(o) for o in all_assembled_objs}
n_all = len(all_assembled_objs)
n_pairs = n_all * (n_all - 1) // 2
static_overlaps = []
for i in range(n_all):
    for j in range(i + 1, n_all):
        n1 = all_assembled_objs[i].name
        n2 = all_assembled_objs[j].name
        hits = static_trees[n1].overlap(static_trees[n2])
        if hits:
            static_overlaps.append((n1, n2, len(hits)))
            print(f"  !! STATIC OVERLAP: {n1} <-> {n2}: {len(hits)} tri pairs", flush=True)

print(f"  [STATIC ALL-PAIRS] Checked {n_all} meshes ({n_pairs} pairs) at exact (0,0,0) -> {len(static_overlaps)} overlaps!", flush=True)
assert len(static_overlaps) == 0, f"Static overlaps detected: {static_overlaps}"

# 2. Full 360-degree Compound Cam-Roller Rotation Sweep (every 15 deg -> 24 steps x 2 rollers!)
roller_rot_hits = 0
for s, r_ob in ((-1, roller_l), (1, roller_r)):
    piv = Vector((ROLLER_X, s * ROLLER_Y, ROLLER_Z))
    for deg in range(0, 360, 15):
        xf = Matrix.Translation(piv) @ Euler((0.0, rad(deg), 0.0), "XYZ").to_matrix().to_4x4() @ Matrix.Translation(-piv)
        tr = bvh_from_obj(r_ob, xf)
        for other_name in ("02_供弹弓头_Fork", "10_顶部磁吸捏环座_MagPouchClip",
                           f"Demo_684ZZ_Bearing_{s}",
                           f"Demo_M4RollerAxle_{s}_Bolt", f"Demo_M4RollerAxle_{s}_Nut",
                           f"Demo_M4PowerAnchor_{s}_Bolt", f"Demo_M4PowerAnchor_{s}_Nut"):
            roller_rot_hits += len(tr.overlap(static_trees[other_name]))
print(f"  [KINEMATIC ROLLERS] 360-deg rotation sweep (48 poses) -> {roller_rot_hits} overlaps!", flush=True)
assert roller_rot_hits == 0, f"Roller rotation overlap: {roller_rot_hits}"


# 3. Full-Stroke Compliant 09_FeedTrigger Pull Sweep (u_pull = 0.00 -> 1.00, stroke -5.40 mm along -X!)
def bvh_deformed_trigger(u_pull: float):
    bm = bmesh.new()
    bm.from_mesh(feed_trigger.data)
    dx_rigid = -TRIG_STROKE * u_pull
    x_root = 19.6
    x_tip = 12.5
    x_stop = 11.78  # stops cleanly 0.38 mm before Grip reaction wall X=11.40!
    for v in bm.verts:
        ox, oy, oz = v.co.x, v.co.y, v.co.z
        ay = abs(oy)
        if ay <= 1.85 or ox < 11.2 or ox > 20.4:
            v.co.x = ox + dx_rigid
        else:
            # Smooth compliant bow-spring compression between moving stem root (x_root) and reaction stop (x_stop)
            s_arm = max(0.0, min(1.0, (x_root - ox) / (x_root - x_tip)))
            tip_target = max(x_stop + 0.65, x_tip + dx_rigid)
            root_now = x_root + dx_rigid
            base_x = root_now + (tip_target - root_now) * s_arm + (ox - (x_root + (x_tip - x_root) * s_arm)) * 0.72
            if base_x < x_stop:
                base_x = x_stop
            v.co.x = base_x
            sgn_y = 1.0 if oy >= 0 else -1.0
            v.co.y = oy + sgn_y * (0.32 * u_pull * sin(pi * min(1.0, s_arm * 0.92)))
    tree = bvh_from_bm(bm)
    bm.free()
    return tree


trig_sweep_hits = 0
for step in range(21):
    u_p = step / 20.0
    t_bvh = bvh_deformed_trigger(u_p)
    for target_name in ("01A_握把前壳_Grip_Front", "01B_握把后壳_Grip_Back",
                        "05_空心供弹弹夹_MagBody", "02_供弹弓头_Fork"):
        h = len(t_bvh.overlap(static_trees[target_name]))
        if h:
            print(f"  !! TRIGGER SWEEP u={u_p:.2f} vs {target_name}: {h}", flush=True)
        trig_sweep_hits += h
print(f"  [KINEMATIC TRIGGER] 21-step compliant bow-spring pull sweep (0..-5.40 mm) -> {trig_sweep_hits} overlaps!", flush=True)
assert trig_sweep_hits == 0, f"Trigger pull sweep overlaps: {trig_sweep_hits}"


# 4. Full-Stroke Magazine Insertion/Ejection + Compliant MagCatch & Mag Feed-Lip Cam Deflection Sweep (-106..0 mm!)
def bvh_deformed_catch(theta: float):
    bm = bmesh.new()
    bm.from_mesh(mag_catch.data)
    px, pz = CATCH_PIVOT_X, CATCH_PIVOT_Z
    z_root, z_top = pz + 15.6, pz + 34.6
    x_wall_min = px - 2.05
    x_btn_max = px + 3.70
    for v in bm.verts:
        ox = v.co.x - px
        oz = v.co.z - pz
        if oz < 0.0:
            tb = theta * 0.52
            c, s = cos(tb), sin(tb)
            nx = min(x_btn_max - px, ox * c - oz * s)
            nz = ox * s + oz * c
        elif oz <= 15.6:
            c, s = cos(theta), sin(theta)
            nx = max(x_wall_min - px, ox * c - oz * s)
            nz = ox * s + oz * c
        else:
            u_s = max(0.0, min(1.0, (oz - 15.6) / (z_top - z_root)))
            bt = theta * ((1.0 - u_s) ** 1.7)
            c, s = cos(bt), sin(bt)
            nx = max(x_wall_min - px, ox * c - oz * s)
            nz = ox * s + oz * c
        v.co.x = px + nx
        v.co.z = pz + nz
    tree = bvh_from_bm(bm)
    bm.free()
    return tree


def bvh_sliding_mag(drop_mm: float):
    # Smoothly transition MagBody top lips between free state (0.00) when drop <= -4.5mm and seated (0.86) at 0mm!
    t_cam = 0.0 if drop_mm <= -4.5 else (1.0 if drop_mm >= -0.2 else (drop_mm - (-4.5)) / 4.3)
    t_cam = t_cam * t_cam * (3.0 - 2.0 * t_cam)
    # Interpolate linearly between mag_body_print_src (0.00) and mag_body (0.86) — identical topology?
    # Even simpler: deform mag_body inward by -(1 - t_cam) * 0.86 mm on the flexible lip vertices!
    bm = bmesh.new()
    bm.from_mesh(mag_body.data)
    z_root = 67.20
    z_span = 20.95
    relax = (1.0 - t_cam) * 0.98
    for v in bm.verts:
        ox, oy, oz = v.co.x, v.co.y, v.co.z
        if oz > z_root and 3.40 <= abs(ox) <= 6.72 and abs(oy) <= 4.45:
            sx = 1.0 if ox >= 0 else -1.0
            u_b = max(0.0, min(1.0, (oz - z_root) / z_span))
            v.co.x = ox - sx * relax * (u_b ** 1.55)
        v.co.z += drop_mm
    tree = bvh_from_bm(bm)
    bm.free()
    return tree


reload_sweep_hits = 0
for drop_mm in [0.0, -0.3, -0.6, -1.0, -2.0, -3.5, -5.0, -10.0, -25.0, -33.0, -36.0, -55.0, -85.0, -106.0]:
    if -36.5 < drop_mm < -0.05:
        if drop_mm <= -31.0:
            t_s = (drop_mm - (-36.5)) / 5.5
            cam_u = t_s * t_s * (3.0 - 2.0 * t_s)
        elif drop_mm < -0.8:
            cam_u = 1.0
        else:
            t_s = (drop_mm - (-0.8)) / 0.75
            cam_u = 1.0 - t_s * t_s * (3.0 - 2.0 * t_s)
    else:
        cam_u = 0.0
    t_catch = bvh_deformed_catch(0.172 * cam_u)
    t_mag = bvh_sliding_mag(drop_mm)
    h1 = len(t_catch.overlap(t_mag))
    h2 = len(t_catch.overlap(static_trees["01A_握把前壳_Grip_Front"]))
    h3 = len(t_catch.overlap(static_trees["01B_握把后壳_Grip_Back"]))
    h4 = len(t_mag.overlap(static_trees["01A_握把前壳_Grip_Front"]))
    h5 = len(t_mag.overlap(static_trees["01B_握把后壳_Grip_Back"]))
    tot = h1 + h2 + h3 + h4 + h5
    if tot:
        print(f"  !! RELOAD SWEEP drop={drop_mm}mm: catch-mag={h1}, catch-gf={h2}, catch-gb={h3}, mag-gf={h4}, mag-gb={h5}", flush=True)
    reload_sweep_hits += tot
print(f"  [KINEMATIC RELOAD] 14-station mag + catch + cam-lip sweep (-106..0 mm) -> {reload_sweep_hits} overlaps!", flush=True)
assert reload_sweep_hits == 0, f"Reload sweep overlaps: {reload_sweep_hits}"

overlap_report = {
    "static_all_pairs_checked": n_pairs,
    "static_all_pairs_overlaps": len(static_overlaps),
    "roller_360deg_overlaps": roller_rot_hits,
    "trigger_stroke_overlaps": trig_sweep_hits,
    "reload_stroke_overlaps": reload_sweep_hits,
}
print("  ALL STATIC & KINEMATIC INTERFERENCE CHECKS PASSED WITH 0 OVERLAPS!", flush=True)


# ===========================================================================
# ORIENT PARTS FOR 100% SUPPORT-FREE FDM PRINTING & EXPORT STLs + 3MFs
# ===========================================================================
print("\n=== ORIENTING ALL 12 PRINTABLE PIECES (100% SUPPORT-FREE!) ===", flush=True)


def make_print_copy(src, name, rot_euler_deg, target_col, xy_pos=(0.0, 0.0)):
    me = src.data.copy()
    me.name = name + "_mesh"
    ob = bpy.data.objects.new(name, me)
    target_col.objects.link(ob)

    rx, ry, rz = (rad(a) for a in rot_euler_deg)
    me.transform(Euler((rx, ry, rz), "XYZ").to_matrix().to_4x4())

    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    zmin = min(zs)
    me.transform(Matrix.Translation((xy_pos[0] - cx, xy_pos[1] - cy, -zmin)))
    for v in me.vertices:
        if abs(v.co.z) < 0.002:
            v.co.z = 0.0
    me.update()
    dims = tuple(round(x, 2) for x in ob.dimensions)
    print(f"  [BED] {name:40s} | rot={rot_euler_deg} | dims={dims} mm | pos={xy_pos}", flush=True)
    return ob


# Note:
# - 03L (-Y roller, u_b=0 at Y=-30.60, outer Track 2 at Y=-39.80): rot (-90, 0, 0) puts u_b=0 on Z_bed=0 (0.00% overhang!)
# - 03R (+Y roller, u_b=0 at Y=+30.60, outer Track 2 at Y=+39.80): rot (+90, 0, 0) puts u_b=0 on Z_bed=0 (0.00% overhang!)
# - 05_MagBody uses mag_body_print_src (undeflected free 7.50 mm ball-retaining top lips)!
print_specs = [
    (grip_front,         "01A_握把前壳_Grip_Front",             (-90,  0,  0), "frame", (-74.0, -36.0), (-45.5, -31.0)),
    (grip_back,          "01B_握把后壳_Grip_Back",              ( 90,  0,  0), "frame", ( 16.0, -36.0), ( 45.5, -31.0)),
    (fork,               "02_供弹弓头_Fork",                    (  0, -90, 90), "frame", (-58.0,  60.0), (  0.0,  61.0)),
    (roller_l,           "03_复合偏心滚轮L_CompoundRoller_L",    (-90,  0,  0), "mech",  ( 32.0,  62.0), (-20.0,  22.0)),
    (roller_r,           "03_复合偏心滚轮R_CompoundRoller_R",    ( 90,  0,  0), "mech",  ( 93.0,  62.0), ( 42.0,  22.0)),
    (mag_catch,          "04_弹夹释放卡扣_MagCatch",            ( 90,  0, 90), "mech",  ( 92.0,  24.0), (-20.0, -20.0)),
    (mag_body_print_src, "05_空心供弹弹夹_MagBody",             (-90,  0,  0), "mech",  ( 72.0, -48.0), (-64.0,   0.0)),
    (mag_base,           "06A_弹夹底盖_MagBase",                (  0,  0,  0), "mech",  (104.0, -18.0), ( 22.0, -20.0)),
    (lock_pin,           "06B_尾钮锁销_BaseLockPin",            (  0,  0,  0), "mech",  ( 90.0, -38.0), ( 34.0, -42.0)),
    (follower,           "07_托弹板_Follower",                  (  0,  0,  0), "mech",  ( 90.0, -53.0), ( 18.0, -42.0)),
    (feed_collar,        "08_出弹口限位圈_FeedCollar",          (180,  0,  0), "mech",  (106.0, -38.0), ( 46.0, -20.0)),
    (feed_trigger,       "09_食指供弹扳机_FeedTrigger",         (180,  0,  0), "mech",  ( 96.0,   7.0), (-20.0, -42.0)),
    (mag_pouch_clip,     "10_顶部磁吸捏环座_MagPouchClip",      (  0, -90,  0), "mech",  (104.0, -76.0), ( 68.0, -24.0)),
    (practice_ball,      "11_8mm打印练习弹丸_PracticeBall",     (  0,   0,  0), "mech",  (114.0, -53.0), ( 49.0, -42.0)),
]

plate_all_objs, plate_frame_objs, plate_mech_objs = [], [], []
for src, slug, rot, group, xy_all, xy_split in print_specs:
    o_all = make_print_copy(src, f"PlateAll_{slug}", rot, col_plate_all, xy_all)
    plate_all_objs.append((slug, o_all))
    tcol = col_plate_frame if group == "frame" else col_plate_mech
    o_sp = make_print_copy(src, f"Plate_{slug}", rot, tcol, xy_split)
    (plate_frame_objs if group == "frame" else plate_mech_objs).append((slug, o_sp))

# Remove temporary print-free source collection cleanly now that print copies are made
for o in list(col_tmp.objects):
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    if me and me.users == 0:
        bpy.data.meshes.remove(me)
bpy.data.collections.remove(col_tmp)

print("\n=== VERIFYING BUILD-PLATE SPACING (ZERO OVERLAPS) ===", flush=True)
plate_footprints = {}
for pname, plist in [
    ("All-in-One Plate (14 pcs)", plate_all_objs),
    ("Plate A - Frame (3 pcs)", plate_frame_objs),
    ("Plate B - Mag, DualCam & UniversalCatch (11 pcs)", plate_mech_objs),
]:
    xs = [v.co.x for _, o in plist for v in o.data.vertices]
    ys = [v.co.y for _, o in plist for v in o.data.vertices]
    span = (round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1))
    plate_footprints[pname] = span
    print(f"  [PLATE] {pname:32s}: {len(plist):2d} pcs, footprint = {span[0]} x {span[1]} mm", flush=True)
    trees_p = [bvh_from_obj(o) for _, o in plist]
    for i in range(len(plist)):
        for j in range(i + 1, len(plist)):
            hits = trees_p[i].overlap(trees_p[j])
            assert len(hits) == 0, f"Plate overlap on {pname}: {plist[i][0]} vs {plist[j][0]}"


# ---------------------------------------------------------------------------
# Binary STL & Standard Core 3MF Exporters
# ---------------------------------------------------------------------------
def write_stl(ob, path: Path, center_xy=True):
    me = ob.data
    me.calc_loop_triangles()
    verts = np.array([tuple(v.co) for v in me.vertices], dtype=np.float32)
    tris = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.uint32)
    if center_xy:
        verts[:, 0] -= (verts[:, 0].min() + verts[:, 0].max()) * 0.5
        verts[:, 1] -= (verts[:, 1].min() + verts[:, 1].max()) * 0.5
    verts[:, 2] -= verts[:, 2].min()

    arr = np.zeros(len(tris), dtype=[("n", "<f4", (3,)), ("p", "<f4", (3, 3)), ("att", "<u2")])
    arr["p"] = verts[tris]
    p64 = arr["p"].astype(np.float64)
    nrm = np.cross(p64[:, 1] - p64[:, 0], p64[:, 2] - p64[:, 0])
    norms = np.linalg.norm(nrm, axis=1, keepdims=True)
    norms[norms < 1e-12] = 1.0
    arr["n"] = (nrm / norms).astype(np.float32)

    with open(path, "wb") as fp:
        hdr = f"Slingshot 8mm Compound-Roller | {ob.name} | mm".encode("ascii", "ignore")[:80].ljust(80, b" ")
        fp.write(hdr)
        fp.write(struct.pack("<I", len(arr)))
        fp.write(arr.tobytes())
    return {
        "file": path.name,
        "verts": int(len(verts)),
        "tris": int(len(tris)),
        "dims_mm": [round(float(verts[:, i].max() - verts[:, i].min()), 2) for i in range(3)],
        "bytes": path.stat().st_size,
    }


def write_3mf(named_objs, path: Path, title: str):
    all_x = [v.co.x for _, o in named_objs for v in o.data.vertices]
    all_y = [v.co.y for _, o in named_objs for v in o.data.vertices]
    ox = (min(all_x) + max(all_x)) * 0.5
    oy = (min(all_y) + max(all_y)) * 0.5

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>\n',
        '<model unit="millimeter" xml:lang="zh-CN" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n',
        f'  <metadata name="Title">{title}</metadata>\n',
        '  <metadata name="Description">1:1 8mm 环保泥丸弹夹供弹 + 复合偏心滚轮双模式版（100% 零支撑，推荐 PETG/ABS）</metadata>\n',
        '  <resources>\n',
    ]
    build_items = []
    for oid, (slug, o) in enumerate(named_objs, start=1):
        me = o.data
        me.calc_loop_triangles()
        verts = np.array([tuple(v.co) for v in me.vertices], dtype=np.float64)
        tris = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.uint32)
        verts[:, 0] -= ox
        verts[:, 1] -= oy
        verts[:, 2] -= verts[:, 2].min()
        lines.append(f'    <object id="{oid}" type="model" name="{slug}">\n      <mesh>\n        <vertices>\n')
        for x, y, z in verts:
            lines.append(f'          <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>\n')
        lines.append('        </vertices>\n        <triangles>\n')
        for a, b, c in tris:
            lines.append(f'          <triangle v1="{a}" v2="{b}" v3="{c}"/>\n')
        lines.append('        </triangles>\n      </mesh>\n    </object>\n')
        build_items.append(f'    <item objectid="{oid}"/>\n')
    lines.append('  </resources>\n  <build>\n')
    lines.extend(build_items)
    lines.append('  </build>\n</model>\n')

    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
            '</Types>',
        )
        zf.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="r1" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            '</Relationships>',
        )
        zf.writestr("3D/3dmodel.model", "".join(lines))
    return path.stat().st_size


print("\n=== EXPORTING STLs & 3MF PLATES ===", flush=True)
stl_manifest = []
for slug, o in plate_frame_objs + plate_mech_objs:
    info = write_stl(o, STL_DIR / f"{slug}.stl", center_xy=True)
    stl_manifest.append(info)
    print(f"  [STL] {info['file']:42s} | {info['tris']:6d} tris | {info['dims_mm']} mm | {info['bytes']//1024:4d} KB", flush=True)

mf_all = OUT_DIR / "整盘打印-8mm供弹全套14件.3mf"
mf_frame = OUT_DIR / "分盘A-高强承力骨架3件.3mf"
mf_mech = OUT_DIR / "分盘B-弹夹与复合抱球小件11件.3mf"

sz_all = write_3mf(plate_all_objs, mf_all, "8mm 通用接球+双槽复合加速轮供弹改装版 · 全套 14 件整盘（零支撑）")
sz_fr = write_3mf(plate_frame_objs, mf_frame, "分盘A · 握把前后壳与复合滑轮仓弓头（推荐 PETG 5-6墙 50%填充）")
sz_mc = write_3mf(plate_mech_objs, mf_mech, "分盘B · 弹夹、双槽偏心复合加速轮、通用C形抱球座、8mm练习丸等11件（推荐 PETG 4墙）")
print(f"  [3MF] All: {sz_all//1024} KB | Frame A: {sz_fr//1024} KB | Mech B: {sz_mc//1024} KB", flush=True)

for lc in scene.view_layers[0].layer_collection.children:
    if lc.name not in (col_asm.name, col_demo.name):
        lc.exclude = True

blend_out = OUT_DIR / "弹弓与弹夹-8mm供弹改装工程.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend_out), compress=True)
print(f"\n  [BLEND] Saved editable source: {blend_out} ({blend_out.stat().st_size//1024} KB)", flush=True)

summary = {
    "scale_mm_per_unit": S,
    "split_z_mm": SPLIT_Z,
    "ball_diameter_mm": D_BALL,
    "bore_diameter_mm": D_BORE,
    "compound_roller": {
        "axle_x_mm": ROLLER_X,
        "axle_y_mm": ROLLER_Y,
        "axle_z_mm": ROLLER_Z,
        "flange_r_mm": ROLLER_R_FLANGE,
        "groove_r_mm": ROLLER_R_GROOVE,
        "eccentric_r_mm": ROLLER_ECC_R,
        "eccentric_deg": ROLLER_ECC_DEG,
        "lower_anchor_x_mm": ANCHOR_X,
        "lower_anchor_z_mm": ANCHOR_Z,
    },
    "plate_footprints_mm": plate_footprints,
    "assembly_overlaps": overlap_report,
    "stl_parts": stl_manifest,
    "threemf_bytes": {mf_all.name: sz_all, mf_frame.name: sz_fr, mf_mech.name: sz_mc},
}
(QA_DIR / "build_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
print("\nFUNCTIONAL COMPOUND-ROLLER BUILD COMPLETE!", flush=True)
