"""The shirt wearer as a Gazebo figure, step 2 of 2 (docs/SIM_PLAN.md phase 10, step 7): Blender 4.2 reads the glTF
written by sim/gazebo/export_person.py and writes COLLADA (Blender 5.3 has no COLLADA export), with the skeleton, the
walking cycle and the baked textures, plus a Gazebo model folder.

    "C:/Program Files/Blender Foundation/Blender 4.2/blender.exe" -b --disable-autoexec --factory-startup \
        --python sim/gazebo/gltf_to_dae.py

Output (git-ignored): sim/gazebo/models/person_shirt/meshes/walk.dae and its textures, model.config, model.sdf.
"""
import shutil
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "sim" / "gazebo" / "models" / "person_shirt"
(OUT / "meshes").mkdir(parents=True, exist_ok=True)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=str(OUT / "gltf" / "person.gltf"))
bpy.context.scene.render.fps = 30
for png in (OUT / "gltf").glob("*.png"):
    shutil.copyfile(png, OUT / "meshes" / png.name)
for ob in bpy.data.objects:
    ob.select_set(True)
print("DAE imported:", [(o.name, o.type) for o in bpy.data.objects],
      "actions:", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions], flush=True)
dae = OUT / "meshes" / "walk.dae"
bpy.ops.wm.collada_export(filepath=str(dae), selected=True, include_armatures=True, include_animations=True,
                          include_all_actions=False, export_animation_type_selection="sample", sampling_rate=1,
                          keep_keyframes=False, apply_modifiers=False, deform_bones_only=True, use_texture_copies=False,
                          export_global_forward_selection="Y", export_global_up_selection="Z", triangulate=True)
(OUT / "model.config").write_text('<?xml version="1.0"?>\n<model><name>person_shirt</name><version>1.0</version><sdf version="1.9">model.sdf</sdf>'
                                  "<description>MPFB person in the measured shirt (sim/gazebo/export_person.py, gltf_to_dae.py); not in git"
                                  "</description></model>\n", encoding="utf-8")
(OUT / "model.sdf").write_text("""<?xml version="1.0"?>
<sdf version="1.9"><model name="person_shirt"><static>true</static><link name="link">
  <visual name="visual"><geometry><mesh><uri>model://person_shirt/meshes/walk.dae</uri></mesh></geometry></visual>
</link></model></sdf>
""", encoding="utf-8")
print(f"DAE wrote {dae} ({dae.stat().st_size // 1024} KB)", flush=True)
