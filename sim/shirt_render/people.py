"""Posable, walking MPFB people with different tops, for Blender 5.3 + MPFB 2.0.18.

The shirt construction follows mpfb_shirt.py (body surface cut with flat planes and
loosened), then keeps the skeleton weights so each person can walk.
"""
import json
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, kdtree, noise
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

OUT = Path(__file__).resolve().parent / "out"
# which shirt textures the target wears: the ones built from the owner's photos (make_textures_real.py) when present
TEXTURES = Path(os.environ.get("SHIRT_TEXTURES", OUT / "real" if (OUT / "real" / "torso_front.png").exists() else OUT))
BLANK = TEXTURES / "blank" if (TEXTURES / "blank").is_dir() else OUT / "blank"
OTHER_PRINT = TEXTURES / "other_print"                    # make_other_print.py (version 3.2 look-alike)
# version 3.5 (C22): the look-alike's print is drawn per person from these (make_other_print.py --variants); with
# OTHER_PRINT_VARIANTS = 1 (the default) only other_print is used, as in versions 3.2 to 3.4
OTHER_PRINT_VARIANTS = 1
# Shirt cut. Fitted 2026-12-03 to the flat-lay photos with shirt_profile.py + shirt_outline.py (flat-outline overlap,
# torso 0.909 -> 0.939, sleeves 0.744 -> 0.880); before that: 0.215 / 0.150 hem, 0.91 sleeve end, 0.020 taper from 0.35,
# chest 1.0 from 0.17 to 0.34.
HEM_SHARE, HEM_A, HEM_B = 0.47, 0.1849, 0.129          # hem height (share of body height); hem ellipse half-axes, m
SLEEVE_END = 1.13                                         # sleeve cut, as a share of the way from elbow to wrist
SLEEVE_R, SLEEVE_TAPER = 0.076, 0.040                     # sleeve radius at the shoulder (m) and how much it narrows
SLEEVE_GROW_FROM, SLEEVE_GROW_TO = 0.0, 0.12             # the sleeve widens to its full size between these shares of the arm
SLEEVE_CUFF_IN = 0.0                                     # how much the sleeve narrows at the cuff (m)
SLEEVE_SEAM_T = 0.15                                      # must match make_textures_real.py (SEAM_T)
SLEEVE_UV = "aligned"                                     # "aligned": texture rows seam (shoulder joint) to cuff (sleeve end); "arm": version 3.2 (15% down the arm to the wrist)
SLEEVE_TAPER_FROM = 0.1                                   # where along the arm (0 shoulder, 1 wrist) the narrowing starts
CHEST_SCALE = 1.2                                         # chest girth the shirt grows to, relative to the hem ellipse
CHEST_FROM, CHEST_TO = 0.10, 0.24                         # the body of the shirt widens from this depth below the neck to this (m)
SHIRT_BASE, RIB_BLUE = (14, 45, 112), (13, 40, 100)      # SHIRT_BASE must match make_textures.py
if (TEXTURES / "base.json").exists():                     # textures from make_textures_real.py carry their own
    _base = json.loads((TEXTURES / "base.json").read_text())
    SHIRT_BASE, RIB_BLUE = tuple(_base["shirt_base"]), tuple(_base["rib"])
FLAT_HALF, TEX_LENGTH = 0.31, 0.85          # must match make_textures.py
FOLD_SHADE_M = 0.0         # version 3.6 (C25): folds shaded in the cloth itself, this deep in metres (0: none). The mesh folds below are smoothed away
CLOTH_GAIN = False          # version 3.7 (C25): a gain on the cloth after the shade node, whose Value stops at 2; no channel over 0.9, so the print stays a real white
FOLD_M = 0.0055          # how far the noise folds push the cloth in and out, in metres; version 3.6 sets it (env_render.py --fold-mm; C25)
HEAD_LEVEL = True        # version 3.4 on; env_render.py sets False for earlier versions (their heads tip back about 20 degrees)
ARM = ("upperarm", "lowerarm", "wrist")
TORSO = ("spine", "clavicle", "shoulder", "breast", "root", "pelvis", "upperleg", "neck")


def linear(rgb):
    return tuple((c / 255 / 12.92) if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4 for c in rgb)


def material(name, rgb=None, image=None, rough=0.9, weave=0.0, sheen=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.08
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Sheen Tint"].default_value = (*linear((90, 120, 190)), 1)
    if image:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image), check_existing=True)
        tex.extension = "REPEAT" if "sleeve" in name else "EXTEND"
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*linear(rgb), 1)
    if weave:
        coord, grain, bump = (nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        grain.inputs["Scale"].default_value = 420
        bump.inputs["Strength"].default_value = weave
        bump.inputs["Distance"].default_value = 0.002
        links.new(coord.outputs["Object"], grain.inputs["Vector"])
        links.new(grain.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        if FOLD_SHADE_M:                  # long soft folds under the weave: noise stretched along the body, bent by a second noise
            stretch, folds, deep = (nodes.new(t) for t in ("ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeBump"))
            stretch.inputs["Scale"].default_value = (1.0, 1.0, 0.45)
            stretch.inputs["Rotation"].default_value = (0.35, 0.5, 0.0)
            folds.inputs["Scale"].default_value = 9.0
            folds.inputs["Detail"].default_value = 2.0
            folds.inputs["Distortion"].default_value = 0.8
            deep.inputs["Strength"].default_value = 1.0
            deep.inputs["Distance"].default_value = FOLD_SHADE_M
            links.new(coord.outputs["Object"], stretch.inputs["Vector"])
            links.new(stretch.outputs["Vector"], folds.inputs["Vector"])
            links.new(folds.outputs["Fac"], deep.inputs["Height"])
            links.new(deep.outputs["Normal"], bump.inputs["Normal"])
    return mat


def ramp(x, lo, hi):
    return min(max((x - lo) / (hi - lo), 0.0), 1.0)


class Person:
    def __init__(self, name, spec):
        """spec: height, gender, skin, hair, legs, shoes (RGB), top (RGB or 'target'), sleeves ('long'|'short')"""
        self.name, self.spec = name, spec
        self.role = "target" if spec["top"] == "target" else "color"
        scene = bpy.context.scene
        body = HumanService.create_human(macro_detail_dict={
            "gender": spec["gender"], "age": spec.get("age", 0.45), "muscle": spec.get("muscle", 0.5),
            "weight": spec.get("weight", 0.5), "proportions": spec.get("proportions", 0.5), "height": 0.55, "cupsize": 0.35,
            "firmness": 0.5, "race": spec.get("race", {"asian": 0.33, "caucasian": 0.34, "african": 0.33})})
        rig = HumanService.add_builtin_rig(body, "default")
        # optional MPFB hair and trousers (.mhclo from the asset packs), fitted to this body and skinned to the rig
        extras = []
        for key, kind, subdiv in (("hair_asset", "Hair", 0), ("pants_asset", "Clothes", 1)):
            if spec.get(key):
                extras.append((key, HumanService.add_mhclo_asset(str(spec[key]), body, asset_type=kind, subdiv_levels=subdiv)))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for mod in body.modifiers:
            mod.show_viewport = mod.type != "MASK"
        self.groups = [g.name for g in body.vertex_groups]
        bones = set(rig.data.bones.keys())
        mesh = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        body_group = self.groups.index("body")
        keep, bone_of = [], []
        for v in mesh.vertices:
            weights = {self.groups[g.group]: g.weight for g in v.groups if g.group < len(self.groups)}
            keep.append(body_group in [g.group for g in v.groups])
            mine = {k: w for k, w in weights.items() if k in bones}
            bone_of.append(max(mine, key=mine.get) if mine else "")
        zs = [v.co.z for v, k in zip(mesh.vertices, keep) if k]
        self.foot, self.k = min(zs), spec["height"] / (max(zs) - min(zs))
        for v in mesh.vertices:                      # work in metres, feet at zero
            v.co = self.place(v.co)
        self.mesh, self.keep, self.bone_of, self.rig = mesh, keep, bone_of, rig
        self.objects = []
        self._build()
        for key, obj in extras:
            self._adopt(key, obj)
        bpy.data.objects.remove(body, do_unlink=True)
        rig.name = name
        rig.scale = (self.k,) * 3
        if spec["top"] == "target":
            self.restyle("target")
        else:
            self.restyle("color", top=spec["top"])
        scene.view_layers[0].update()

    def place(self, p):
        return Vector((p.x * self.k, p.y * self.k, (p.z - self.foot) * self.k))

    def unplace(self, p):
        return Vector((p.x / self.k, p.y / self.k, p.z / self.k + self.foot))

    def joint(self, bone):
        return self.place(self.rig.data.bones[bone].head_local)

    def _load(self, select):
        bm = bmesh.new()
        bm.from_mesh(self.mesh)
        ids = bm.verts.layers.int.new("orig")
        for i, v in enumerate(bm.verts):
            v[ids] = i
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (self.keep[v[ids]] and select(v[ids]))], context="VERTS")
        return bm, ids

    def _attach(self, name, mesh):
        """Make a skinned object from a mesh in metres."""
        for v in mesh.vertices:
            v.co = self.unplace(v.co)
        obj = bpy.data.objects.new(f"{self.name}_{name}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        if not obj.vertex_groups:
            for g in self.groups:
                obj.vertex_groups.new(name=g)
        obj.parent = self.rig
        obj.modifiers.new("skin", "ARMATURE").object = self.rig
        obj["person"] = self.name
        self.objects.append(obj)
        return obj

    def _adopt(self, key, obj):
        """Re-parent an MPFB clothes or hair object to the rig the way _attach does (rig space, no parent inverse).

        Trousers take the person's legs colour; hair keeps its own alpha cards, tinted to the hair colour."""
        bpy.context.view_layer.update()
        to_rig = self.rig.matrix_world.inverted() @ obj.matrix_world
        obj.parent = None
        obj.data.transform(to_rig, shape_keys=True)
        obj.matrix_world = Matrix.Identity(4)
        obj.parent = self.rig
        obj.matrix_parent_inverse = Matrix.Identity(4)
        skin = [m for m in obj.modifiers if m.type == "ARMATURE"]
        if skin:
            skin[0].object = self.rig
        else:
            obj.modifiers.new("skin", "ARMATURE").object = self.rig
        obj["person"] = self.name
        self.extras = getattr(self, "extras", []) + [obj]
        if key == "pants_asset":
            # under the shirt, pull the trousers in toward the body so they cannot poke through it; they keep their
            # waistband, so a lifted hem shows trousers, not an open tube (a cut below the hem did, seen from above)
            under = [v for v in obj.data.vertices if self.place(v.co).z > self.hem_z - 0.04]
            if under:
                cy = sum(v.co.y for v in under) / len(under)
                for v in under:
                    v.co.x *= 0.88
                    v.co.y = cy + (v.co.y - cy) * 0.88
                for key in (obj.data.shape_keys.key_blocks if obj.data.shape_keys else []):
                    for v in under:
                        key.data[v.index].co = v.co
            obj.data.materials.clear()
            obj.data.materials.append(self.paint["legs"])
        else:
            for mat in obj.data.materials:
                tree = mat.node_tree
                bsdf = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                link = next((l for l in tree.links if bsdf and l.to_socket == bsdf.inputs["Base Color"]), None)
                if link is None:
                    continue
                tint = tree.nodes.new("ShaderNodeMix")
                tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
                sockets = {s.identifier: s for s in tint.inputs}
                result = next(s for s in tint.outputs if s.identifier == "Result_Color")
                sockets["Factor_Float"].default_value = 1.0
                tree.links.new(link.from_socket, sockets["A_Color"])
                tree.links.new(result, bsdf.inputs["Base Color"])
                self.hair_tints = getattr(self, "hair_tints", []) + [sockets["B_Color"]]
            self._tint_hair(self.spec["hair"])
        self.objects.append(obj)

    def _tint_hair(self, rgb):
        """The pack textures are mid-brown; scale them so the hair comes out near rgb."""
        for socket in getattr(self, "hair_tints", []):
            socket.default_value = (*[min(1.0, c * 3.0) for c in linear(rgb)], 1)

    def _build(self):
        spec, mesh, bone_of = self.spec, self.mesh, self.bone_of
        height = spec["height"]
        arms = {s: (self.joint(f"upperarm01.{s}"), self.joint(f"wrist.{s}")) for s in "LR"}
        elbows = {s: self.joint(f"lowerarm01.{s}") for s in "LR"}
        neck = self.joint("neck01")
        collar_front, collar_back = neck.z - 0.030, neck.z + 0.022
        self.collar_front = collar_front
        hem_z = self.hem_z = HEM_SHARE * height
        split_z = self.joint("upperleg01.L").z + 0.015
        short = spec["sleeves"] == "short"

        def along_arm(co, s):
            shoulder, wrist = arms[s]
            elbow = elbows[s]
            upper, lower = (elbow - shoulder).length, (wrist - elbow).length
            best = None
            for start, end, before, length, lo, hi in ((shoulder, elbow, 0.0, upper, -0.3, 1.0),
                                                       (elbow, wrist, upper, lower, 0.0, 1.3)):
                seg = end - start
                f = min(max((co - start).dot(seg) / seg.length_squared, lo), hi)
                point = start + seg * f
                d = (co - point).length
                if best is None or d < best[0]:
                    best = (d, (before + f * length) / (upper + lower), point, seg.normalized())
            return best[1], best[2], best[3]

        def cut(bm, faces, point, normal):
            geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=point, plane_no=normal, clear_outer=True, dist=1e-5)

        # ---------- top ----------
        bm, ids = self._load(lambda i: bone_of[i].startswith(ARM)
                             or (bone_of[i].startswith(TORSO) and mesh.vertices[i].co.z > split_z - 0.1))
        arm_layer = bm.faces.layers.int.new("arm")
        for f in bm.faces:
            sides = [bone_of[v[ids]][-1] if bone_of[v[ids]].startswith(ARM) else "" for v in f.verts]
            f[arm_layer] = {"": 0, "L": 1, "R": 2}[max(set(sides), key=sides.count)]
        for number, s in ((1, "L"), (2, "R")):
            wrist = arms[s][1]
            if short:
                point, normal = arms[s][0].lerp(elbows[s], 0.68), (elbows[s] - arms[s][0]).normalized()
                beyond = [f for f in bm.faces if f[arm_layer] == number and along_arm(f.calc_center_median(), s)[0] > 0.18]
            else:
                point, normal = elbows[s].lerp(wrist, SLEEVE_END), (wrist - elbows[s]).normalized()
                beyond = [f for f in bm.faces if f[arm_layer] == number and along_arm(f.calc_center_median(), s)[0] > 0.75]
            cut(bm, beyond, point, normal)
        cut(bm, [f for f in bm.faces if f[arm_layer] == 0], Vector((0, 0, split_z)), Vector((0, 0, -1)))
        near_neck = [f for f in bm.faces if abs(f.calc_center_median().x) < 0.16 and f.calc_center_median().z > collar_front - 0.07]
        slope = (collar_back - collar_front) / 0.13
        cut(bm, near_neck, Vector((0, neck.y, (collar_front + collar_back) / 2)), Vector((0, -slope, 1)).normalized())
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=0.6)
        inner = [v for v in bm.verts if not v.is_boundary]
        torso_inner = [v for v in inner if all(f[arm_layer] == 0 for f in v.link_faces)]
        for round_ in range(22):
            bmesh.ops.smooth_vert(bm, verts=inner if round_ < 6 else torso_inner, factor=0.5,
                                  use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * 0.014

        def vertex_arm(v):
            flags = [f[arm_layer] for f in v.link_faces]
            return max(set(flags), key=flags.count) if flags else 0

        torso = [v for v in bm.verts if vertex_arm(v) == 0]
        torso_y = sum(v.co.y for v in torso) / len(torso)
        for v in bm.verts:
            number = vertex_arm(v)
            if number == 0:
                w = ramp(neck.z - v.co.z, CHEST_FROM, CHEST_TO)
                rho = math.hypot(v.co.x / (HEM_A * CHEST_SCALE), (v.co.y - torso_y) / (HEM_B * CHEST_SCALE))
                if 0.3 < rho < 1.0:
                    grow = 1 + (1 / rho - 1) * w * 0.92
                    v.co.x *= grow
                    v.co.y = torso_y + (v.co.y - torso_y) * grow
            else:
                t, centre, _ = along_arm(v.co, "L" if number == 1 else "R")
                radial = v.co - centre
                want = (SLEEVE_R - SLEEVE_TAPER * ramp(t, SLEEVE_TAPER_FROM, 0.8)) - SLEEVE_CUFF_IN * ramp(t, 0.84, 0.95)
                if short:
                    want = 0.066
                if radial.length and radial.length < want:
                    v.co = centre + radial * (1 + (want / radial.length - 1) * ramp(t, SLEEVE_GROW_FROM, SLEEVE_GROW_TO))

        ring = [e for e in bm.edges if e.is_boundary and e.link_faces[0][arm_layer] == 0
                and all(abs(v.co.z - split_z) < 0.03 for v in e.verts)]
        start_of = {v: v.co.copy() for e in ring for v in e.verts}
        hanging = {}
        steps = 12
        for step in range(1, steps + 1):
            made = bmesh.ops.extrude_edge_only(bm, edges=ring)["geom"]
            new_verts = [g for g in made if isinstance(g, bmesh.types.BMVert)]
            fresh = set(new_verts)
            ring = [g for g in made if isinstance(g, bmesh.types.BMEdge) and all(v in fresh for v in g.verts)]
            parent = {v: next(e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in fresh) for v in new_verts}
            f = step / steps
            for v in new_verts:
                start = start_of[parent[v]]
                rho = math.hypot(start.x / HEM_A, (start.y - torso_y) / HEM_B) or 1.0
                spread = max(1.02 / rho, 1.0)              # cloth hangs straight or flares out, never tucks in under the hips
                target = Vector((start.x * spread, torso_y + (start.y - torso_y) * spread))
                xy = start.xy.lerp(target, min(1.0, f * 1.6))
                v.co = (xy.x, xy.y, split_z + (hem_z - split_z) * f)
                start_of[v] = start
                hanging[v] = f
            for g in made:
                if isinstance(g, bmesh.types.BMFace):
                    g[arm_layer] = 0
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        for v in bm.verts:
            if not v.is_boundary:
                fold = noise.noise(Vector((v.co.x * 13, v.co.y * 13, v.co.z * 7 + len(self.name))))
                v.co += v.normal * fold * FOLD_M * (1.0 + 1.2 * ramp(hem_z + 0.2 - v.co.z, 0.0, 0.2))
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.35,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
        elbow_zone = [v for v in bm.verts if not v.is_boundary and any(f[arm_layer] for f in v.link_faces)
                      and 0.36 < along_arm(v.co, "L" if v.co.x > 0 else "R")[0] < 0.66]
        for _ in range(10):
            bmesh.ops.smooth_vert(bm, verts=elbow_zone, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()

        # skin weights: the part of the shirt below the waist swings only partly with the thighs
        deform = bm.verts.layers.deform.verify()
        index = {n: i for i, n in enumerate(self.groups)}
        for v in bm.verts:
            if v in hanging:
                side = "L" if v.co.x > 0 else "R"
                leg = 0.5 * hanging[v] * min(1.0, abs(v.co.x) / 0.1)
                v[deform].clear()
                v[deform][index["root"]] = 1.0 - leg
                v[deform][index[f"upperleg01.{side}"]] = leg
            elif vertex_arm(v) == 0:
                moved = sum(w for g, w in v[deform].items() if self.groups[g].startswith("upperleg"))
                if moved:
                    for g in [g for g, _ in v[deform].items() if self.groups[g].startswith("upperleg")]:
                        del v[deform][g]
                    v[deform][index["root"]] = v[deform].get(index["root"], 0.0) + moved

        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            f.smooth = True
            number = f[arm_layer]
            c = f.calc_center_median()
            if number == 0:
                front = c.y < torso_y
                f.material_index = 0 if front else 1
                for loop in f.loops:
                    co = loop.vert.co
                    theta = math.atan2(co.x / HEM_A, (torso_y - co.y if front else co.y - torso_y) / HEM_B)
                    x = theta / (math.pi / 2) * FLAT_HALF * (1 if front else -1)
                    loop[uv].uv = (0.5 + x / (2 * FLAT_HALF), 1 - (collar_front - co.z) / TEX_LENGTH)
            else:
                s = "L" if number == 1 else "R"
                f.material_index = 2 if s == "L" else 3
                upper, lower = (elbows[s] - arms[s][0]).length, (arms[s][1] - elbows[s]).length
                t_end = (upper + SLEEVE_END * lower) / (upper + lower)          # the sleeve's end as a share of the arm
                turn = 1 if s == "L" else -1
                us = []
                for loop in f.loops:
                    t, centre, unit = along_arm(loop.vert.co, s)
                    ahead = Vector((0, -1, 0)) - unit * Vector((0, -1, 0)).dot(unit)
                    ahead.normalize()
                    outward = unit.cross(ahead)
                    if outward.x * turn < 0:
                        outward.negate()
                    radial = loop.vert.co - centre
                    phi = math.atan2(radial.dot(outward), radial.dot(ahead))
                    row = SLEEVE_SEAM_T + (1 - SLEEVE_SEAM_T) * t / t_end if (SLEEVE_UV == "aligned" and not short) else t
                    us.append([0.5 + turn * phi / (2 * math.pi), min(max(1 - row, 0.002), 0.998)])
                if max(u for u, _ in us) - min(u for u, _ in us) > 0.5:
                    for item in us:
                        if item[0] < 0.5:
                            item[0] += 1
                for loop, item in zip(f.loops, us):
                    loop[uv].uv = item

        edges = {e for e in bm.edges if e.is_boundary}
        loops = []
        while edges:
            e = edges.pop()
            chain = [e.verts[0], e.verts[1]]
            while True:
                nxt = next((x for x in chain[-1].link_edges if x in edges), None)
                if nxt is None:
                    break
                edges.discard(nxt)
                chain.append(nxt.other_vert(chain[-1]))
            if len(chain) > 12:
                loops.append([v.co.copy() for v in chain])
        knit = dict(rough=0.95, weave=0.5, sheen=0.12)
        self.controls = []
        mats = [self._fabric(n, knit) for n in ("torso_front", "torso_back", "sleeve_L", "sleeve_R")]
        rib_rgb = RIB_BLUE
        out = bpy.data.meshes.new(f"{self.name}_top")
        bm.to_mesh(out)
        bm.free()
        for m in mats:
            out.materials.append(m)
        weights = [[(g.group, g.weight) for g in v.groups] for v in out.vertices]
        tree = kdtree.KDTree(len(out.vertices))
        for i, v in enumerate(out.vertices):
            tree.insert(v.co, i)
        tree.balance()
        top = self._attach("top", out)

        # rib bands along the cuts, skinned like the nearest shirt vertex
        rib = material(f"{self.name}_rib", rib_rgb, **knit)
        self.paint = {"rib": rib}
        for n, points in enumerate(loops):
            curve = bpy.data.curves.new(f"{self.name}_band{n}", "CURVE")
            curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0085, 2
            spline = curve.splines.new("POLY")
            spline.points.add(len(points) - 1)
            for i, p in enumerate(points):
                spline.points[i].co = (*p, 1)
            spline.use_cyclic_u = (points[0] - points[-1]).length < 0.06
            holder = bpy.data.objects.new("tmp", curve)
            bpy.context.scene.collection.objects.link(holder)
            band = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(holder, do_unlink=True)
            band.materials.clear()
            band.materials.append(rib)
            nearest = [tree.find(v.co)[1] for v in band.vertices]
            obj = self._attach(f"band{n}", band)
            for v, i in zip(band.vertices, nearest):
                for g, w in weights[i]:
                    obj.vertex_groups[g].add([v.index], w, "REPLACE")
        self.top = top

        # ---------- skin, trousers, shoes ----------
        covered = 0.20 if short else 0.82
        bm, ids = self._load(lambda i: not (bone_of[i].startswith(("upperarm", "lowerarm"))
                                            and along_arm(mesh.vertices[i].co, bone_of[i][-1])[0] < covered))
        bm.normal_update()
        moves = []
        for v in bm.verts:
            name, z = bone_of[v[ids]], v.co.z
            if name.startswith(("spine", "breast", "clavicle", "shoulder", "root", "pelvis")) and hem_z + 0.02 < z < collar_front - 0.03:
                moves.append((v, -0.016))
            elif name.startswith(("upperleg", "lowerleg", "pelvis", "root")) and z <= hem_z + 0.02:
                moves.append((v, 0.014 if z > 0.1 else 0.0))
            elif name.startswith(("foot", "toe")):
                moves.append((v, 0.012))
        for v, d in moves:
            v.co += v.normal * d
        for f in bm.faces:
            name = [bone_of[v[ids]] for v in f.verts]
            z = f.calc_center_median().z
            if z < 0.095:
                f.material_index = 2
            elif z < split_z + 0.12 and any(n.startswith(("upperleg", "lowerleg", "pelvis", "root", "spine", "foot")) for n in name):
                f.material_index = 1
            else:
                f.material_index = 0
            f.smooth = True
        under = bpy.data.meshes.new(f"{self.name}_under")
        bm.to_mesh(under)
        bm.free()
        for key, rough, weave in (("skin", 0.55, 0.0), ("legs", 0.9, 0.6), ("shoes", 0.6, 0.0)):
            self.paint[key] = material(f"{self.name}_{key}", spec[key], rough=rough, weave=weave)
            under.materials.append(self.paint[key])
        self.under = self._attach("under", under)

        # ---------- hair ----------
        bm, ids = self._load(lambda i: bone_of[i].startswith(("head", "oculi", "orbicularis", "temporalis", "levator", "oris",
                                                             "jaw", "tongue", "special", "risorius", "eye")) or bone_of[i] == "")
        low = height - (0.24 if spec["gender"] < 0.5 else 0.17)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (v.co.z > height - 0.075 or (v.co.z > low and v.co.y > neck.y - 0.02))],
                         context="VERTS")
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * 0.011
        hair = bpy.data.meshes.new(f"{self.name}_hair")
        bm.to_mesh(hair)
        bm.free()
        self.paint["hair"] = material(f"{self.name}_hair", spec["hair"], rough=0.85, weave=1.0)
        hair.materials.append(self.paint["hair"])
        self._attach("hair", hair)

    def _fabric(self, slot, knit):
        """Every top is cut from the same cloth, so that only print and colour can differ.

        printed=1 shows the shirt texture, printed=0 the same cloth without print; both go through
        one hue/saturation node. tint=1 instead recolours the cloth grain and fade to any colour."""
        mat = material(f"{self.name}_{slot}", image=TEXTURES / f"{slot}.png", **knit)
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        bsdf = nodes["Principled BSDF"]
        printed = next(n for n in nodes if n.type == "TEX_IMAGE")
        blank = nodes.new("ShaderNodeTexImage")
        blank.image = bpy.data.images.load(str(BLANK / f"{slot}.png"), check_existing=True)
        blank.extension = printed.extension

        def mix():
            node = nodes.new("ShaderNodeMix")
            node.data_type = "RGBA"
            sockets = {s.identifier: s for s in node.inputs}
            result = next(s for s in node.outputs if s.identifier == "Result_Color")
            return sockets["Factor_Float"], sockets["A_Color"], sockets["B_Color"], result

        def math_node(operation, a, b=None):
            node = nodes.new("ShaderNodeVectorMath")
            node.operation = operation
            for i, value in enumerate((a, b)):
                if value is None:
                    continue
                if isinstance(value, bpy.types.NodeSocket):
                    links.new(value, node.inputs[i])
                else:
                    node.inputs[i].default_value = value
            return node

        show_print, a, b, shirt = mix()
        links.new(blank.outputs["Color"], a)
        links.new(printed.outputs["Color"], b)
        shade = nodes.new("ShaderNodeHueSaturation")
        links.new(shirt, shade.inputs["Color"])
        # tinted cloth: colour * (1 + grain * (blank / base - 1))
        ratio = math_node("DIVIDE", blank.outputs["Color"], linear(SHIRT_BASE))
        offset = math_node("SUBTRACT", ratio.outputs[0], (1.0, 1.0, 1.0))
        grain = math_node("SCALE", offset.outputs[0])
        lifted = math_node("ADD", grain.outputs[0], (1.0, 1.0, 1.0))
        colour = math_node("MULTIPLY", lifted.outputs[0], (0.1, 0.1, 0.1))
        tint, a, b, final = mix()
        gain = None
        if CLOTH_GAIN:
            gain = math_node("MULTIPLY", shade.outputs["Color"], (1.0, 1.0, 1.0))
            links.new(math_node("MINIMUM", gain.outputs[0], (0.9, 0.9, 0.9)).outputs[0], a)
        else:
            links.new(shade.outputs["Color"], a)
        links.new(colour.outputs[0], b)
        links.new(final, bsdf.inputs["Base Color"])
        self.controls.append({"print": show_print, "tint": tint, "shade": shade, "gain": gain.inputs[1] if gain else None,
                              "grain": grain.inputs["Scale"], "colour": colour.inputs[1],
                              "printed": printed, "own_print": printed.image, "slot": slot})
        return mat

    def restyle(self, role=None, shirt=(1.0, 1.0, 0.5), top=None, grain=1.0, print_variant=1, **colours):
        """New look for this scene.

        role "target": the printed shirt. role "blue_long_exact": the very same cloth and shade
        without print. Any other role: cloth tinted to the colour in top.
        shirt = (brightness, saturation, hue 0.5 = unchanged) for the first two."""
        for key, rgb in colours.items():
            self.paint[key].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*linear(rgb), 1)
        if role is None:
            return
        self.role = role
        same_cloth = role in ("target", "blue_long_exact", "print_long")
        for c in self.controls:
            # print_long (version 3.2): the same cloth with another white print (make_other_print.py)
            folder = OTHER_PRINT if print_variant <= 1 else OTHER_PRINT.with_name(f"other_print_{print_variant}")
            other = folder / f"{c['slot']}.png"
            if role == "print_long" and other.exists():
                c["printed"].image = bpy.data.images.load(str(other), check_existing=True)
            elif c["printed"].image != c["own_print"]:
                c["printed"].image = c["own_print"]
            c["print"].default_value = 1.0 if role in ("target", "print_long") else 0.0
            c["tint"].default_value = 0.0 if same_cloth else 1.0
            if same_cloth:
                node = c["shade"]
                node.inputs["Value"].default_value, node.inputs["Saturation"].default_value = shirt[0], shirt[1]
                node.inputs["Hue"].default_value = shirt[2]
            else:
                c["grain"].default_value = grain
                c["colour"].default_value = linear(top)
        rib = tuple(min(255, int(v * shirt[0])) for v in RIB_BLUE) if same_cloth else tuple(int(v * 0.88) for v in top)
        self.paint["rib"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*linear(rib), 1)

    @property
    def is_target(self):
        return self.role == "target"

    # ---------- posing ----------
    def _turn(self, bone, rotation):
        """Rotate a bone about the skeleton's own axes (as they are in the rest pose)."""
        pb = self.rig.pose.bones[bone]
        rest = pb.bone.matrix_local.to_3x3()
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (rest.inverted() @ rotation @ rest).to_quaternion()

    def walk(self, phase, stride=1.0):
        """phase 0..1 is one full walking cycle; stride 0 is standing with arms down."""
        rad = math.radians
        s, c = math.sin(2 * math.pi * phase), math.cos(2 * math.pi * phase)

        def rx(a):
            return Matrix.Rotation(rad(a), 3, "X")       # negative swings a hanging limb forward (-Y)

        for side, sign in (("L", 1), ("R", -1)):
            swing, lift = sign * s * stride, max(0.0, sign * c) * stride
            self._turn(f"upperleg01.{side}", rx(-27 * swing))
            self._turn(f"lowerleg01.{side}", rx(5 * stride + 52 * lift ** 1.5))
            self._turn(f"foot.{side}", rx(-14 * lift + 8 * max(0.0, swing)))
            down = Matrix.Rotation(rad(sign * 31), 3, "Y")
            self._turn(f"upperarm01.{side}", rx(19 * swing) @ down)
            self._turn(f"lowerarm01.{side}", rx(-(12 + 16 * max(0.0, -swing))))

    def mocap(self, points, joints):
        """Pose the body from one motion-capture pose (mocap_poses.py: joint positions, body facing -Y, Z up).

        Each mapped bone is swung so it points along the matching segment; the hips and chest are also turned so
        the line across them matches. Clavicles, twist bones, hands and the head keep their rest pose."""
        P = {n: Vector(x) for n, x in zip(joints, points)}
        bones, pose = self.rig.data.bones, self.rig.pose.bones
        rest = {b.name: b.matrix_local.copy() for b in bones}
        posed = {}

        def frame(side, up):
            z = up.normalized()
            x = (side - z * side.dot(z)).normalized()
            return Matrix((x, z.cross(x), z)).transposed()

        def mid(a, b):
            return (a + b) / 2

        swing = {"spine05": ("Spine", "Chest"), "spine04": ("Spine", "Chest"), "spine03": ("Chest", "Neck"),
                 "spine02": ("Chest", "Neck"), "neck01": ("Neck", "Head"), "neck02": ("Neck", "Head"), "neck03": ("Neck", "Head")}
        for s in "LR":
            swing.update({f"upperarm01.{s}": (f"UpperArm_{s}", f"LowerArm_{s}"), f"lowerarm01.{s}": (f"LowerArm_{s}", f"Hand_{s}"),
                          f"upperleg01.{s}": (f"UpperLeg_{s}", f"LowerLeg_{s}"), f"lowerleg01.{s}": (f"LowerLeg_{s}", f"Foot_{s}"),
                          f"foot.{s}": (f"Foot_{s}", f"Toes_{s}")})

        def visit(bone):
            name = bone.name
            link = (posed[bone.parent.name] @ rest[bone.parent.name].inverted() @ rest[name]) if bone.parent else rest[name]
            m0 = link.copy()

            def head(other):          # where another bone's head is now, if nothing between them has turned yet
                return (m0 @ rest[name].inverted() @ rest[other]).translation

            turn = None
            if name == "root":
                src = frame(P["UpperLeg_L"] - P["UpperLeg_R"], P["Spine"] - mid(P["UpperLeg_L"], P["UpperLeg_R"]))
                hips = mid(head("upperleg01.L"), head("upperleg01.R"))
                turn = src @ frame(head("upperleg01.L") - head("upperleg01.R"), head("spine04") - hips).inverted()
            elif name == "spine01":
                src = frame(P["UpperArm_L"] - P["UpperArm_R"], P["Neck"] - P["Chest"])
                turn = src @ frame(head("upperarm01.L") - head("upperarm01.R"), head("neck01") - head("spine01")).inverted()
            elif name in swing:
                a, b = swing[name]
                turn = m0.col[1].xyz.rotation_difference(P[b] - P[a]).to_matrix()
            m = m0
            if turn is not None:
                h = m0.translation.copy()
                m = Matrix.Translation(h) @ turn.to_4x4() @ Matrix.Translation(-h) @ m0
            if name == "head" and HEAD_LEVEL:
                # The clips give the neck's line but not the head's attitude. The neck bones are swung onto that line, which
                # is 10-20 degrees more upright than this skeleton's rest neck; left to follow them, the head tipped back by
                # that much (audit finding 66: 18-25 degrees in every posed person, versions 3 to 3.3). The head instead keeps
                # its rest attitude relative to the chest, so it turns and leans with the torso and looks ahead.
                anchor = bones["neck01"].parent.name
                keep = (posed[anchor] @ rest[anchor].inverted() @ rest[name]).to_3x3()
                m = Matrix.Translation(m0.translation) @ keep.to_4x4()
            posed[name] = m
            pb = pose[name]
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = (link.inverted() @ m).to_quaternion()
            pb.location = (0, 0, 0)
            for child in bone.children:
                visit(child)

        for bone in bones:
            if bone.parent is None:
                visit(bone)

    def stand_on_ground(self, location, heading):
        """Put the person at (x, y) facing heading degrees (0 faces -Y), lowest foot on the ground."""
        self.rig.location = (location[0], location[1], 0)
        self.rig.rotation_euler = (0, 0, math.radians(heading))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        shoe = self.under.evaluated_get(dg)
        matrix = shoe.matrix_world
        lowest = min((matrix @ v.co).z for v in shoe.data.vertices)
        self.rig.location.z = -lowest
        bpy.context.view_layer.update()

    def show(self, visible):
        for obj in self.objects:
            obj.hide_render = not visible
            obj.hide_viewport = not visible
