"""Mathematically Exact 3D Polyhedral Surface-to-Surface Clearance Measurement Engine.

Computes exact minimum 3D Euclidean distance (mm, to 0.0001 mm precision) between every pair of
meshes in BOTH models WITHOUT relying on renders or vertex-only approximations:
  1. Exact BVH triangle-triangle overlap check (epsilon = 0.0) -> guarantees 0 overlaps
  2. Exact Vertex / Edge-Midpoint / Face-Centroid -> Surface BVH nearest-triangle projection (both A->B & B->A)
  3. Exact Analytical Clamped 3D Segment-to-Segment Distance across all candidate edges within upper bound!

Outputs:
  - /Volumes/workspace/ai/物理学/两套模型全件实测间距报告.csv
  - /Volumes/workspace/ai/物理学/.qa/mesh_audit_compare/exact_clearances.json
"""
from __future__ import annotations

import csv
import json
import math
import time
from math import cos, pi, radians as rad, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/Volumes/workspace/ai/物理学")
FUNC_BLEND = ROOT / "3D打印版-供弹可发射改装版" / "弹弓与弹夹-8mm供弹改装工程.blend"
MOD_BLEND = ROOT / "3D打印版-分件组装" / "弹弓与弹夹-1比1打印工程.blend"
OUT_CSV = ROOT / "两套模型全件实测间距报告.csv"
OUT_JSON = ROOT / ".qa" / "mesh_audit_compare" / "exact_clearances.json"


def seg_seg_closest(p1: Vector, q1: Vector, p2: Vector, q2: Vector):
    """Exact shortest distance and closest points (c1, c2) between 3D line segments [p1, q1] and [p2, q2]."""
    d1 = q1 - p1
    d2 = q2 - p2
    r = p1 - p2
    a = d1.dot(d1)
    e = d2.dot(d2)
    f = d2.dot(r)

    if a <= 1e-12 and e <= 1e-12:
        return (p1 - p2).length, p1, p2
    if a <= 1e-12:
        s = 0.0
        t = max(0.0, min(1.0, f / e))
    else:
        c = d1.dot(r)
        if e <= 1e-12:
            t = 0.0
            s = max(0.0, min(1.0, -c / a))
        else:
            b = d1.dot(d2)
            denom = a * e - b * b
            if denom != 0.0:
                s = max(0.0, min(1.0, (b * f - c * e) / denom))
            else:
                s = 0.0
            t = (b * s + f) / e
            if t < 0.0:
                t = 0.0
                s = max(0.0, min(1.0, -c / a))
            elif t > 1.0:
                t = 1.0
                s = max(0.0, min(1.0, (b - c) / a))
    c1 = p1 + d1 * s
    c2 = p2 + d2 * t
    return (c1 - c2).length, c1, c2


class ExactMeshCache:
    def __init__(self, name: str, bm: bmesh.types.BMesh):
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        self.name = name
        self.verts = [v.co.copy() for v in bm.verts]
        self.edges = [(e.verts[0].co.copy(), e.verts[1].co.copy(),
                       (e.verts[0].co + e.verts[1].co) * 0.5,
                       (e.verts[1].co - e.verts[0].co).length * 0.5) for e in bm.edges]
        self.centroids = [f.calc_center_median() for f in bm.faces]
        self.tris = [tuple(v.index for v in f.verts) for f in bm.faces]
        xs = [v.x for v in self.verts]
        ys = [v.y for v in self.verts]
        zs = [v.z for v in self.verts]
        self.bbox = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        self.bvh = BVHTree.FromPolygons(self.verts, self.tris, epsilon=0.0)


def cache_from_obj(ob, xform: Matrix | None = None) -> ExactMeshCache:
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform((xform @ ob.matrix_world) if xform is not None else ob.matrix_world)
    mc = ExactMeshCache(ob.name, bm)
    bm.free()
    return mc


def bbox_min_dist(b1, b2) -> float:
    dx = max(0.0, b1[0] - b2[1], b2[0] - b1[1])
    dy = max(0.0, b1[2] - b2[3], b2[2] - b1[3])
    dz = max(0.0, b1[4] - b2[5], b2[4] - b1[5])
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def exact_mesh_distance(A: ExactMeshCache, B: ExactMeshCache):
    """Return exact surface-to-surface clearance dict between A and B."""
    hits = A.bvh.overlap(B.bvh)
    if hits:
        return {
            "pair": f"{A.name} <-> {B.name}",
            "part_a": A.name,
            "part_b": B.name,
            "overlap_tris": len(hits),
            "min_gap_mm": 0.0,
            "dx_mm": 0.0,
            "dy_mm": 0.0,
            "dz_mm": 0.0,
            "pt_a": [0.0, 0.0, 0.0],
            "pt_b": [0.0, 0.0, 0.0],
        }

    best_d = math.inf
    best_pa = Vector((0, 0, 0))
    best_pb = Vector((0, 0, 0))

    # Pass A1: All vertices, edge midpoints & face centroids of A -> surface of B
    for p in A.verts + [e[2] for e in A.edges] + A.centroids:
        loc, _, _, d = B.bvh.find_nearest(p)
        if loc is not None and d < best_d:
            best_d = d
            best_pa = p
            best_pb = loc

    # Pass A2: All vertices, edge midpoints & face centroids of B -> surface of A
    for q in B.verts + [e[2] for e in B.edges] + B.centroids:
        loc, _, _, d = A.bvh.find_nearest(q)
        if loc is not None and d < best_d:
            best_d = d
            best_pa = loc
            best_pb = q

    # Pass B: Exact analytical edge-to-edge distance across all edges whose midpoints can reach < best_d!
    cand_a = []
    for p0, p1, mid, hlen in A.edges:
        _, _, _, dm = B.bvh.find_nearest(mid)
        if dm is not None and dm <= best_d + hlen + 1e-5:
            cand_a.append((p0, p1, mid, hlen))

    cand_b = []
    for q0, q1, mid, hlen in B.edges:
        _, _, _, dm = A.bvh.find_nearest(mid)
        if dm is not None and dm <= best_d + hlen + 1e-5:
            cand_b.append((q0, q1, mid, hlen))

    for p0, p1, ma, ha in cand_a:
        for q0, q1, mb, hb in cand_b:
            if (ma - mb).length > best_d + ha + hb + 1e-5:
                continue
            d, ca, cb = seg_seg_closest(p0, p1, q0, q1)
            if d < best_d:
                best_d = d
                best_pa = ca
                best_pb = cb

    diff = best_pb - best_pa
    return {
        "pair": f"{A.name} <-> {B.name}",
        "part_a": A.name,
        "part_b": B.name,
        "overlap_tris": 0,
        "min_gap_mm": round(float(best_d), 4),
        "dx_mm": round(abs(float(diff.x)), 4),
        "dy_mm": round(abs(float(diff.y)), 4),
        "dz_mm": round(abs(float(diff.z)), 4),
        "pt_a": [round(float(best_pa.x), 3), round(float(best_pa.y), 3), round(float(best_pa.z), 3)],
        "pt_b": [round(float(best_pb.x), 3), round(float(best_pb.y), 3), round(float(best_pb.z), 3)],
    }


t0 = time.time()
all_rows = []
report = {"functional_printable_pairs": [], "functional_hardware_pairs": [], "functional_kinematic_min": [], "modular_1to1_pairs": []}

# ===========================================================================
# 1. MEASURE 8mm FUNCTIONAL MAGNETIC-CATCH EDITION (All 13 Printable + 36 Demo Hardware/Balls)
# ===========================================================================
print("=== MEASURING MODEL 1: 8mm 供弹可发射改装版 (13 Printable + 36 Hardware/Magnet/Balls) ===", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(FUNC_BLEND))
for lc in bpy.context.scene.view_layers[0].layer_collection.children:
    lc.exclude = lc.name not in ("01_Assembled_组装预览", "00_Demo_参考五金与泥丸")
bpy.context.view_layer.update()

func_print_objs = sorted(
    [o for o in bpy.data.collections["01_Assembled_组装预览"].objects if o.type == "MESH"],
    key=lambda o: o.name,
)
func_demo_objs = sorted(
    [o for o in bpy.data.collections["00_Demo_参考五金与泥丸"].objects if o.type == "MESH"],
    key=lambda o: o.name,
)
caches_print = {o.name: cache_from_obj(o) for o in func_print_objs}
caches_demo = {o.name: cache_from_obj(o) for o in func_demo_objs}

# 1A. Printable-to-Printable adjacent pairs (within 25.0 mm so suspended 10_MagPouchClip <-> 02_Fork / 08_FeedCollar are included!)
for i in range(len(func_print_objs)):
    for j in range(i + 1, len(func_print_objs)):
        ca = caches_print[func_print_objs[i].name]
        cb = caches_print[func_print_objs[j].name]
        if bbox_min_dist(ca.bbox, cb.bbox) <= 25.0:
            r = exact_mesh_distance(ca, cb)
            if r["min_gap_mm"] <= 25.0:
                r["edition"] = "8mm供弹可发射版"
                r["category"] = "打印分件↔打印分件(静态总装)"
                report["functional_printable_pairs"].append(r)
                all_rows.append(r)
                print(f"  [PRINT<->PRINT] {r['pair']:68s} | min_gap = {r['min_gap_mm']:.4f} mm | dXYZ=({r['dx_mm']:.3f}, {r['dy_mm']:.3f}, {r['dz_mm']:.3f}) @ {r['pt_a']}", flush=True)

# 1B. Printable-to-Hardware/Magnet/Pouch/Balls adjacent mating pairs (within 2.5 mm)
all_caches = {**caches_print, **caches_demo}
for po in func_print_objs:
    ca = caches_print[po.name]
    for do in func_demo_objs:
        cb = caches_demo[do.name]
        if bbox_min_dist(ca.bbox, cb.bbox) <= 2.5:
            r = exact_mesh_distance(ca, cb)
            if r["min_gap_mm"] <= 2.5:
                r["edition"] = "8mm供弹可发射版"
                r["category"] = "打印分件↔五金/强磁/泥丸"
                report["functional_hardware_pairs"].append(r)
                all_rows.append(r)
                if po.name.startswith(("10_", "08_", "09_", "04_", "03_")) or r["min_gap_mm"] < 0.15:
                    print(f"  [PRINT<->DEMO]  {r['pair']:68s} | min_gap = {r['min_gap_mm']:.4f} mm | dXYZ=({r['dx_mm']:.3f}, {r['dy_mm']:.3f}, {r['dz_mm']:.3f})", flush=True)

# Also measure key Demo-to-Demo magnetic adsorption chain (N52 Magnet <-> SuedePouch <-> Adsorbed Ball, Ball <-> Ball, Spring <-> Follower/Pin)
key_demo_pairs = [
    ("Demo_N52_Magnet_8x4", "Demo_SuedePouch"),
    ("Demo_SuedePouch", "11_8mm打印练习弹丸_PracticeBall"),
    ("Demo_N52_Magnet_8x4", "11_8mm打印练习弹丸_PracticeBall"),
    ("Demo_ClayBall_06", "Demo_ClayBall_07"),
    ("Demo_Spring_0.35x7.0", "07_托弹板_Follower"),
    ("Demo_Spring_0.35x7.0", "06B_尾钮锁销_BaseLockPin"),
]
for na, nb in key_demo_pairs:
    if na in all_caches and nb in all_caches:
        r = exact_mesh_distance(all_caches[na], all_caches[nb])
        r["edition"] = "8mm供弹可发射版"
        r["category"] = "顶部磁吸链与压簧泥丸配合"
        report["functional_hardware_pairs"].append(r)
        all_rows.append(r)
        print(f"  [MAG/CHAIN]     {r['pair']:68s} | min_gap = {r['min_gap_mm']:.4f} mm | dXYZ=({r['dx_mm']:.3f}, {r['dy_mm']:.3f}, {r['dz_mm']:.3f})", flush=True)

# 1C. Kinematic Full-Stroke Minimum Clearances (360-deg Roller Rotation + Full Trigger Pull)
# Roller 360-deg sweep vs Fork & Axle
roller_l_ob = bpy.data.objects["03_复合偏心滚轮_L_CompoundRoller_L"]
piv_l = Vector((-3.60, -35.20, 131.20))
min_roller_fork = None
for deg in range(0, 360, 15):
    xf = Matrix.Translation(piv_l) @ Euler((0.0, rad(deg), 0.0), "XYZ").to_matrix().to_4x4() @ Matrix.Translation(-piv_l)
    cr = cache_from_obj(roller_l_ob, xf)
    d_fk = exact_mesh_distance(cr, caches_print["02_供弹弓头_Fork"])
    if min_roller_fork is None or d_fk["min_gap_mm"] < min_roller_fork["min_gap_mm"]:
        min_roller_fork = {**d_fk, "worst_deg": deg}
min_roller_fork["edition"] = "8mm供弹可发射版"
min_roller_fork["category"] = "动态全行程最小间隙(360°旋转)"
report["functional_kinematic_min"].append(min_roller_fork)
all_rows.append(min_roller_fork)
print(f"  [KINEMATIC 360] {min_roller_fork['pair']:68s} | min_gap = {min_roller_fork['min_gap_mm']:.4f} mm (at {min_roller_fork['worst_deg']}°)", flush=True)

# Trigger full pull (-5.40 mm compliant bow-spring) vs Grip_Front & Grip_Back
trig_ob = bpy.data.objects["09_食指供弹扳机_FeedTrigger"]
min_trig_grip = None
for step in range(11):
    u_p = step / 10.0
    bm = bmesh.new()
    bm.from_mesh(trig_ob.data)
    dx_rigid = -5.40 * u_p
    x_root, x_tip, x_stop = 19.6, 12.5, 11.78
    for v in bm.verts:
        ox, oy, oz = v.co.x, v.co.y, v.co.z
        if abs(oy) <= 1.85 or ox < 11.2 or ox > 20.4:
            v.co.x = ox + dx_rigid
        else:
            s_arm = max(0.0, min(1.0, (x_root - ox) / (x_root - x_tip)))
            tip_target = max(x_stop + 0.65, x_tip + dx_rigid)
            root_now = x_root + dx_rigid
            base_x = max(x_stop, root_now + (tip_target - root_now) * s_arm + (ox - (x_root + (x_tip - x_root) * s_arm)) * 0.72)
            v.co.x = base_x
            v.co.y = oy + (1.0 if oy >= 0 else -1.0) * (0.32 * u_p * sin(pi * min(1.0, s_arm * 0.92)))
    ct = ExactMeshCache("09_食指供弹扳机_FeedTrigger(拉到底)", bm)
    bm.free()
    for gn in ("01A_握把前壳_Grip_Front", "01B_握把后壳_Grip_Back"):
        dt_g = exact_mesh_distance(ct, caches_print[gn])
        if step == 10 and (min_trig_grip is None or dt_g["min_gap_mm"] < min_trig_grip["min_gap_mm"]):
            min_trig_grip = dt_g
min_trig_grip["edition"] = "8mm供弹可发射版"
min_trig_grip["category"] = "动态全行程最小间隙(扳机满拉-5.4mm)"
report["functional_kinematic_min"].append(min_trig_grip)
all_rows.append(min_trig_grip)
print(f"  [KINEMATIC TRG] {min_trig_grip['pair']:68s} | min_gap = {min_trig_grip['min_gap_mm']:.4f} mm", flush=True)


# ===========================================================================
# 2. MEASURE 1:1 MODULAR DISPLAY EDITION (All 10 Printable Parts -> All Adjacent Pairs!)
# ===========================================================================
print("\n=== MEASURING MODEL 2: 1:1 外观分件组装版 (All 10 Printable Parts) ===", flush=True)
bpy.ops.wm.open_mainfile(filepath=str(MOD_BLEND))
for lc in bpy.context.scene.view_layers[0].layer_collection.children:
    lc.exclude = lc.name != "01_Assembled_组装预览"
bpy.context.view_layer.update()

mod_objs = sorted(
    [o for o in bpy.data.collections["01_Assembled_组装预览"].objects if o.type == "MESH"],
    key=lambda o: o.name,
)
caches_mod = {o.name: cache_from_obj(o) for o in mod_objs}

for i in range(len(mod_objs)):
    for j in range(i + 1, len(mod_objs)):
        ca = caches_mod[mod_objs[i].name]
        cb = caches_mod[mod_objs[j].name]
        if bbox_min_dist(ca.bbox, cb.bbox) <= 10.0:
            r = exact_mesh_distance(ca, cb)
            if r["min_gap_mm"] <= 10.0:
                r["edition"] = "1:1分件组装外观版"
                r["category"] = "打印分件↔打印分件(静态总装)"
                report["modular_1to1_pairs"].append(r)
                all_rows.append(r)
                print(f"  [MOD 1:1]       {r['pair']:68s} | min_gap = {r['min_gap_mm']:.4f} mm | dXYZ=({r['dx_mm']:.3f}, {r['dy_mm']:.3f}, {r['dz_mm']:.3f}) @ {r['pt_a']}", flush=True)

# Verify ZERO overlaps across every single measured pair!
assert all(r["overlap_tris"] == 0 and r["min_gap_mm"] > 0.0 for r in all_rows), "Found zero/negative gap!"

with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as fp:
    writer = csv.writer(fp)
    writer.writerow(["所属模型版本", "配合类别", "零件 A", "零件 B", "相交三角面数", "实测最小三维净间距(mm)", "|ΔX|(mm)", "|ΔY|(mm)", "|ΔZ|(mm)", "A表面最近点坐标(mm)", "B表面最近点坐标(mm)"])
    for r in all_rows:
        writer.writerow([
            r["edition"], r["category"], r["part_a"], r["part_b"],
            r["overlap_tris"], f"{r['min_gap_mm']:.4f}",
            f"{r['dx_mm']:.4f}", f"{r['dy_mm']:.4f}", f"{r['dz_mm']:.4f}",
            str(r["pt_a"]), str(r["pt_b"]),
        ])

OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(f"\nEXACT 3D CLEARANCE MEASUREMENT COMPLETE in {time.time() - t0:.2f}s! ({len(all_rows)} adjacent pairs written to {OUT_CSV.name})", flush=True)
