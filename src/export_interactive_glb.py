"""Export the 12 verified functional 8mm compound-roller slingshot printable parts as a clean,
Three.js-ready GLB (scaled by 0.02 -> ~3.10 units tall, Y-up, clean ASCII node names,
exact mechanical pivots on MagCatch and both Compound Cam-Rollers!).

Run:
  "/Applications/Blender 5.3.app/Contents/MacOS/Blender" -b \
      "/Volumes/workspace/ai/物理学/3D打印版-供弹可发射改装版/弹弓与弹夹-8mm供弹改装工程.blend" \
      --factory-startup --python-exit-code 1 -P src_print_functional/export_interactive_glb.py
"""
from __future__ import annotations

from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "3D打印版-供弹可发射改装版"
OUT_GLB = OUT_DIR / "弹弓与弹夹-8mm供弹改装版.glb"

SCALE = 0.02  # 50 mm = 1.0 Three.js unit -> 155 mm tall ~= 3.10 units!

sc = bpy.context.scene
for lc in sc.view_layers[0].layer_collection.children:
    lc.exclude = False
bpy.context.view_layer.update()

asm = {o.name: o for o in bpy.data.collections["01_Assembled_组装预览"].objects}

# Export mapping: (src_name, clean_ascii_node_name, pivot_mm, hex_srgb, metallic, roughness)
SPEC = [
    ("01A_握把前壳_Grip_Front",             "Part_GripFront",   (  0.0,   0.0,   0.0), (0.64, 0.69, 0.75, 1.0), 0.72, 0.30),
    ("01B_握把后壳_Grip_Back",              "Part_GripBack",    (  0.0,   0.0,   0.0), (0.50, 0.56, 0.62, 1.0), 0.70, 0.32),
    ("02_供弹弓头_Fork",                    "Part_Fork",        (  0.0,   0.0,   0.0), (0.66, 0.72, 0.78, 1.0), 0.74, 0.28),
    ("03_复合偏心滚轮_L_CompoundRoller_L",   "Part_RollerL",     ( -3.60, -35.20, 131.20), (0.82, 0.86, 0.90, 1.0), 0.86, 0.20),
    ("03_复合偏心滚轮_R_CompoundRoller_R",   "Part_RollerR",     ( -3.60,  35.20, 131.20), (0.82, 0.86, 0.90, 1.0), 0.86, 0.20),
    ("04_弹夹释放卡扣_MagCatch",            "Part_MagCatch",    (-14.0,   0.0,  45.0), (0.94, 0.34, 0.08, 1.0), 0.10, 0.36),
    ("05_空心供弹弹夹_MagBody",             "Part_MagBody",     (  0.0,   0.0,   0.0), (0.72, 0.77, 0.82, 1.0), 0.76, 0.27),
    ("06A_弹夹底盖_MagBase",                "Part_MagBase",     (  0.0,   0.0,   0.0), (0.16, 0.19, 0.22, 1.0), 0.22, 0.46),
    ("06B_尾钮锁销_BaseLockPin",            "Part_LockPin",     (  0.0,   0.0,   0.0), (0.94, 0.34, 0.08, 1.0), 0.12, 0.36),
    ("07_托弹板_Follower",                  "Part_Follower",    (  0.0,   0.0,   0.0), (0.94, 0.34, 0.08, 1.0), 0.08, 0.38),
    ("08_出弹口限位圈_FeedCollar",          "Part_FeedCollar",   (  0.0,   0.0,   0.0), (0.06, 0.78, 0.56, 1.0), 0.08, 0.36),
    ("09_食指供弹扳机_FeedTrigger",         "Part_FeedTrigger",  (  0.0,   0.0,   0.0), (0.94, 0.34, 0.08, 1.0), 0.10, 0.36),
    ("10_顶部磁吸捏环座_MagPouchClip",      "Part_MagPouchClip", (  0.00,   0.00, 137.10), (0.24, 0.28, 0.34, 1.0), 0.38, 0.35),
]

col_exp = bpy.data.collections.new("_GLB_Export")
sc.collection.children.link(col_exp)

export_objs = []
for src_name, node_name, piv_mm, col_rgba, met, rough in SPEC:
    src = asm[src_name]
    me = src.data.copy()
    me.name = node_name + "_Mesh"
    piv = Vector(piv_mm)
    me.transform(Matrix.Scale(SCALE, 4) @ Matrix.Translation(-piv))
    me.update()

    mat = bpy.data.materials.new("Mat_" + node_name)
    bs = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = col_rgba
    bs.inputs["Metallic"].default_value = met
    bs.inputs["Roughness"].default_value = rough
    me.materials.clear()
    me.materials.append(mat)

    ob = bpy.data.objects.new(node_name, me)
    ob.location = piv * SCALE
    col_exp.objects.link(ob)
    export_objs.append(ob)

bpy.ops.object.select_all(action="DESELECT")
for ob in export_objs:
    ob.select_set(True)
bpy.context.view_layer.objects.active = export_objs[0]

bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format="GLB",
    use_selection=True,
    export_yup=True,
    export_apply=True,
    export_normals=True,
    export_texcoords=False,
    export_materials="EXPORT",
    export_draco_mesh_compression_enable=False,
)

print(f"GLB EXPORTED: {OUT_GLB.name} ({OUT_GLB.stat().st_size:,} bytes, {len(export_objs)} named parts)")
