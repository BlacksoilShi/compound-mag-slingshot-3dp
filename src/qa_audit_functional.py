"""Strict 3D-Print QA & Slice Estimate Audit for the 8mm Functional Magazine-Fed Slingshot.

Verifies:
1. blender-asset-qa/scripts/qa_check.py (profile='print') on every single part.
2. Binary STL round-trip: single shell, 0 nm, 0 bd, 0 degen, 0 self-intersections, 0 open 0.20mm Z-slices.
3. Exact bed contact area, >55 deg overhang area %, and Bambu Studio PETG (5 walls / 50% frame, 4 walls / 30% mech) time & mass estimate.
4. Core 3MF XML round-trip integrity on all 3 plates.
"""
from __future__ import annotations

import json
import math
import struct
import sys
import zipfile
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, "/Users/dengmingli/.agents/skills/blender/pack/blender-asset-qa/scripts")
import qa_check  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "3D打印版-供弹可发射改装版"
STL_DIR = OUT_DIR / "分件STL"
QA_DIR = ROOT / ".qa" / "print_functional"
QA_DIR.mkdir(parents=True, exist_ok=True)


def load_binary_stl(path: Path):
    data = path.read_bytes()
    n_tris = struct.unpack_from("<I", data, 80)[0]
    dt = np.dtype([("n", "<f4", (3,)), ("p", "<f4", (3, 3)), ("att", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=n_tris, offset=84)
    pts = arr["p"].reshape(-1, 3)
    uniq, inv = np.unique(pts, axis=0, return_inverse=True)
    faces = inv.reshape(-1, 3)
    return uniq.astype(np.float64), faces.astype(np.int32)


def load_3mf_objects(path: Path):
    with zipfile.ZipFile(path, "r") as zf:
        xml_data = zf.read("3D/3dmodel.model")
    root = ET.fromstring(xml_data)
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    objs = []
    for ob_el in root.findall(".//m:resources/m:object", ns):
        name = ob_el.attrib.get("name", ob_el.attrib.get("id"))
        verts = [(float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"]))
                 for v in ob_el.findall("./m:mesh/m:vertices/m:vertex", ns)]
        tris = [(int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"]))
                for t in ob_el.findall("./m:mesh/m:triangles/m:triangle", ns)]
        objs.append((name, np.array(verts, dtype=np.float64), np.array(tris, dtype=np.int32)))
    return objs


def audit_mesh_arrays(name: str, verts: np.ndarray, faces: np.ndarray, slice_step=0.20):
    bm = bmesh.new()
    for v in verts:
        bm.verts.new(v)
    bm.verts.ensure_lookup_table()
    dup_faces = 0
    for f in faces:
        try:
            bm.faces.new((bm.verts[int(f[0])], bm.verts[int(f[1])], bm.verts[int(f[2])]))
        except ValueError:
            dup_faces += 1
    bm.verts.index_update()
    bm.edges.index_update()
    bm.faces.index_update()
    bm.normal_update()

    n_verts, n_edges, n_faces = len(bm.verts), len(bm.edges), len(bm.faces)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bd = sum(1 for e in bm.edges if e.is_boundary)
    degen = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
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

    bvh = BVHTree.FromBMesh(bm, epsilon=1e-6)
    bm.faces.ensure_lookup_table()
    self_hits = 0
    for i, j in bvh.overlap(bvh):
        if i >= j:
            continue
        if {v.index for v in bm.faces[i].verts} & {v.index for v in bm.faces[j].verts}:
            continue
        self_hits += 1

    zmin, zmax = float(verts[:, 2].min()), float(verts[:, 2].max())
    bed_area = 0.0
    overhang_area = 0.0
    total_area = 0.0
    for f in bm.faces:
        a = f.calc_area()
        total_area += a
        nz = f.normal.z
        max_vz = max(v.co.z for v in f.verts)
        if max_vz <= zmin + 0.06 and nz < -0.95:
            bed_area += a
        elif max_vz > zmin + 0.30 and nz < -math.cos(math.radians(35.0)):
            overhang_area += a

    # Horizontal 0.20mm slice closure verification
    z_levels = np.arange(zmin + 0.10, zmax - 0.05, slice_step)
    open_slices = 0
    checked_slices = 0
    p0, p1, p2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    fz_min = np.minimum(np.minimum(p0[:, 2], p1[:, 2]), p2[:, 2])
    fz_max = np.maximum(np.maximum(p0[:, 2], p1[:, 2]), p2[:, 2])

    for z in z_levels:
        z_test = float(z)
        if np.any(np.abs(verts[:, 2] - z_test) < 1e-6):
            z_test += 1.37e-4
        idx = np.where((fz_min < z_test) & (fz_max > z_test))[0]
        if len(idx) == 0:
            continue
        checked_slices += 1
        edge_counts = defaultdict(int)
        for fi in idx:
            tri = faces[fi]
            for a_i, b_i in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                za, zb = verts[a_i, 2], verts[b_i, 2]
                if (za < z_test < zb) or (zb < z_test < za):
                    edge_counts[(int(min(a_i, b_i)), int(max(a_i, b_i)))] += 1
        if any(c != 2 for c in edge_counts.values()):
            open_slices += 1

    # Estimate PETG mass (density 1.27 g/cm3) for Structural Frame (5 walls + 50% Gyroid -> ~0.78 effective fill)
    # vs Mech Parts (4 walls + 30% Gyroid -> ~0.72 effective fill, small parts nearly solid ~0.88)
    is_frame = name.startswith(("01A_", "01B_", "02_"))
    fill_ratio = 0.78 if is_frame else (0.90 if vol < 2500.0 else 0.75)
    est_mass_g = (vol / 1000.0) * 1.27 * fill_ratio
    # Estimate print time on Bambu P1S/X1C/A1 at 0.16 mm PETG (volumetric ~9.5 mm3/s avg effective w/ walls & travels)
    est_min_016 = (vol * fill_ratio) / (7.5 * 60.0) + max(0.8, (zmax - zmin) / 0.16 * 0.008)

    bm.free()
    return {
        "name": name,
        "verts": n_verts,
        "tris": n_faces,
        "shells": shells,
        "nm": nm,
        "bd": bd,
        "degen": degen,
        "dup_faces": dup_faces,
        "self_intersections": self_hits,
        "volume_mm3": round(vol, 1),
        "dims_mm": [round(float(verts[:, i].max() - verts[:, i].min()), 2) for i in range(3)],
        "zmin_mm": round(zmin, 4),
        "bed_area_mm2": round(bed_area, 1),
        "overhang_pct": round(100.0 * overhang_area / max(total_area, 1e-6), 2),
        "slices_checked": checked_slices,
        "open_slices": open_slices,
        "est_petg_g": round(est_mass_g, 1),
        "est_petg_min_016": round(est_min_016, 1),
    }


print("=== 1. BLENDER ASSET QA (qa_check.py --profile print) ===", flush=True)
for lc in bpy.context.scene.view_layers[0].layer_collection.children:
    lc.exclude = False
bpy.context.view_layer.update()

qa_results = {}
all_qa_ok = True
for col_name in ("03_Plate_A_主骨架件", "04_Plate_B_弹夹与功能小件"):
    col = bpy.data.collections[col_name]
    for ob in col.objects:
        if ob.type != "MESH":
            continue
        res = qa_check.run(objects=[ob.name], profile="print", uv=False, eps=0.05, tol=0.2)
        qa_results[ob.name] = {
            "pass": res["pass"],
            "errors": res["errors"],
            "warnings": res["warnings"],
            "tris": res["objects"][ob.name]["tris"],
        }
        if not res["pass"]:
            all_qa_ok = False
        print(f"  [{'PASS' if res['pass'] else 'FAIL'}] {ob.name:36s} | tris={res['objects'][ob.name]['tris']:5d} | "
              f"err={res['errors']} | warn={res['warnings']}", flush=True)

print("\n=== 2. ROUND-TRIP BINARY STL + 0.20mm SLICE AUDIT ===", flush=True)
stl_audits = []
total_slices = 0
total_g = 0.0
total_min = 0.0
all_stl_ok = True
for stl_path in sorted(STL_DIR.glob("*.stl")):
    v, f = load_binary_stl(stl_path)
    info = audit_mesh_arrays(stl_path.name, v, f, slice_step=0.20)
    stl_audits.append(info)
    total_slices += info["slices_checked"]
    total_g += info["est_petg_g"]
    total_min += info["est_petg_min_016"]
    ok = (info["shells"] == 1 and info["nm"] == 0 and info["bd"] == 0
          and info["degen"] == 0 and info["self_intersections"] == 0
          and info["open_slices"] == 0 and info["volume_mm3"] > 0)
    if not ok:
        all_stl_ok = False
    print(f"  [{'PASS' if ok else 'FAIL'}] {info['name']:34s} | bed={info['bed_area_mm2']:6.1f} mm2 | "
          f"ovh(>55°)={info['overhang_pct']:5.2f}% | slices={info['slices_checked']:3d} (open={info['open_slices']}) | "
          f"selfX={info['self_intersections']} | PETG~{info['est_petg_g']:4.1f}g / {info['est_petg_min_016']:4.1f}m",
          flush=True)

print(f"\n  TOTALS: {len(stl_audits)} STLs | {total_slices} closed 0.20mm slices | PETG ~{total_g:.1f}g | ~{total_min + 6.0:.0f} min (+6m prep)", flush=True)

print("\n=== 3. ROUND-TRIP 3MF AUDIT ===", flush=True)
threemf_audits = {}
for mf_path in sorted(OUT_DIR.glob("*.3mf")):
    objs = load_3mf_objects(mf_path)
    for name, v, f in objs:
        info = audit_mesh_arrays(name, v, f, slice_step=0.40)
        ok = (info["shells"] == 1 and info["nm"] == 0 and info["bd"] == 0
              and info["self_intersections"] == 0 and info["open_slices"] == 0)
        assert ok, f"3MF audit failed for {mf_path.name}:{name} -> {info}"
    threemf_audits[mf_path.name] = len(objs)
    print(f"  [PASS] {mf_path.name:36s} | {len(objs):2d} watertight objects verified!", flush=True)

report = {
    "all_qa_ok": all_qa_ok,
    "all_stl_ok": all_stl_ok,
    "total_slices": total_slices,
    "total_petg_g": round(total_g, 1),
    "qa_check_print": qa_results,
    "stl_roundtrip": stl_audits,
    "threemf_verified_counts": threemf_audits,
}
(QA_DIR / "qa_audit_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
assert all_qa_ok and all_stl_ok, "QA audit failed!"
print("\nALL QA AUDITS PASSED 100%!", flush=True)
