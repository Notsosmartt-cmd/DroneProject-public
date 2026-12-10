"""Weather and extra lighting for env_render.py (used only with --weather; off, nothing here runs).

Kinds, picked per still:
  clear      the Poly Haven sky as before
  haze       light atmospheric haze: visibility 375-1,500 m (beta 0.002-0.008 per metre)
  fog        fog: visibility 50-200 m (beta 0.015-0.06)
  rain       overcast sky, rain streaks in front of the camera, haze from the rain (beta 0.004-0.015)
  snow       overcast sky, falling flakes, haze from the snow (beta 0.005-0.02)
  dawn_dusk  Blender's physical sky (multiple scattering) with the sun 2-10 degrees up, no Poly Haven sky
  high_sun   the physical sky with the sun 55-72 degrees up

Haze, fog, rain and snow use the standard daytime fog model (Koschmieder; as Foggy Cityscapes): each pixel becomes
J * t + A * (1 - t) with t = exp(-beta * distance), A the sky's horizon colour, distance from the render's depth pass
(capped at 800 m for the sky). It is applied in the compositor, in linear light before the view transform, so it costs
almost nothing and adds no noise; the compositor stays on for every render (fog 0 when clear). Rain streaks and snow flakes are one mesh object of thin camera-facing quads inside the
camera's view (one object, so the renderer's hand-over stays cheap); they cast no shadows. During the identification
pass the compositor is switched off and the streaks and flakes are hidden; the person's transmittance t at their
distance is recorded instead, for the label rule.
"""
import math
from contextlib import contextmanager

import bpy
import numpy as np
from mathutils import Vector

from sky_common import weather_pool

KINDS = {"clear": 0.45, "haze": 0.15, "fog": 0.08, "rain": 0.10, "snow": 0.07, "dawn_dusk": 0.08, "high_sun": 0.07}
OVERCAST_ONLY = {"fog", "rain", "snow"}
PHYSICAL_SKY = {"dawn_dusk", "high_sun"}
SKY_CAP_M = 800.0


class Weather:
    def __init__(self, scene, cam, sky, width, height):
        self.scene, self.cam, self.sky, self.size = scene, cam, sky, (width, height)
        self.view_layer = bpy.context.view_layer
        self.view_layer.use_pass_z = True
        self.horizon = {}
        self.particles = None
        self.kind = "clear"
        self.undo = []
        self.volumes = self._scene_volumes()
        self.volumes_hidden = False
        self._build_compositor()
        self._build_physical_sky()

    # ---------- compositor: the fog model ----------
    def _build_compositor(self):
        tree = bpy.data.node_groups.new("weather_fog", "CompositorNodeTree")
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        n, link = tree.nodes, tree.links.new
        rl = n.new("CompositorNodeRLayers")
        cap = n.new("ShaderNodeMath"); cap.operation = "MINIMUM"; cap.inputs[1].default_value = SKY_CAP_M
        mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        exp = n.new("ShaderNodeMath"); exp.operation = "EXPONENT"
        air = n.new("CompositorNodeRGB")
        mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
        out = n.new("NodeGroupOutput")
        link(rl.outputs["Depth"], cap.inputs[0])
        link(cap.outputs[0], mul.inputs[0])
        link(mul.outputs[0], exp.inputs[0])
        link(exp.outputs[0], mix.inputs["Factor"])
        link(air.outputs["Color"], mix.inputs[6])          # A: the air light (factor 0)
        link(rl.outputs["Image"], mix.inputs[7])           # B: the rendered image (factor 1)
        link(mix.outputs[2], out.inputs[0])
        self.tree, self.beta_node, self.air_node = tree, mul, air
        self.scene.compositing_node_group = tree
        # The compositor stays on for every render; no fog is beta 0 (output unchanged: identification pass identical bit
        # for bit, image within 1 of 255). Switching it on and off between renders crashed Cycles in heavy scenes
        # (ccl::Scene::need_motion, 2026-12-04).
        self.scene.render.use_compositing = True

    def _fog(self, beta, colour):
        self.beta_node.inputs[1].default_value = -beta
        self.air_node.outputs["Color"].default_value = (*colour, 1.0)
        self._hide_volumes(beta > 0)

    def _scene_volumes(self):
        """The scene's own haze boxes (mesh objects with a volume material, e.g. Summer garden, Winter forest)."""
        def has_volume(m):
            return m and m.use_nodes and m.node_tree and any("Volume" in n.bl_idname for n in m.node_tree.nodes)
        return [o for o in self.scene.objects if o.type == "MESH" and not o.hide_render
                and any(has_volume(sl.material) for sl in o.material_slots)]

    def _hide_volumes(self, hide):
        """Hide the scene's haze boxes while the fog model is on. Cycles' depth pass takes one sample per pixel; inside a
        volume about a third of camera samples scatter before reaching a surface and leave no depth, so the fog model
        read those pixels as sky and painted them air-coloured (speckle over everything, batch a of 3.1: Summer garden
        and Winter forest, 36% of surface pixels). The fog model stands in for the scene's own haze when it is on."""
        if hide != self.volumes_hidden:
            for o in self.volumes:
                o.hide_render = hide
            self.volumes_hidden = hide

    fog_colour_mode = "horizon"     # "above_trees" (version 3.2): the band 12-30 degrees up, clear of trees and ground

    def horizon_colour(self, sky_name):
        """Mean linear colour of the sky image within 6 degrees of the horizon, times the sky's strength. With
        fog_colour_mode "above_trees", the band 12-30 degrees above the horizon instead: where trees or ground fill the
        horizon band the fog came out near black (version 3.1 known fault, pool.json)."""
        if sky_name not in self.horizon:
            img = self.sky.images[sky_name]
            w, h = img.size
            px = np.empty(w * h * 4, np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(h, w, 4)[..., :3]
            if self.fog_colour_mode == "above_trees":
                band = px[int(h * (0.5 + 12 / 180)):int(h * (0.5 + 30 / 180))]
            else:
                band = px[int(h * (0.5 - 6 / 180)):int(h * (0.5 + 6 / 180))]
            self.horizon[sky_name] = band.reshape(-1, 3).mean(0)
        return tuple(float(c) * self.sky.background.inputs["Strength"].default_value for c in self.horizon[sky_name])

    # ---------- physical sky for low and high sun ----------
    def _build_physical_sky(self):
        world = bpy.data.worlds.new("physical_sky")
        world.use_nodes = True
        nodes, links = world.node_tree.nodes, world.node_tree.links
        self.phys_bg = nodes["Background"]
        self.phys = nodes.new("ShaderNodeTexSky")
        self.phys.sky_type = "MULTIPLE_SCATTERING"
        self.phys.sun_disc = True
        links.new(self.phys.outputs["Color"], self.phys_bg.inputs["Color"])
        self.phys_world = world

    def _physical_sky(self, elevation_deg, azimuth_deg, strength):
        self.phys.sun_elevation = math.radians(elevation_deg)
        self.phys.sun_rotation = math.radians(azimuth_deg)
        self.phys_bg.inputs["Strength"].default_value = strength
        self.scene.world = self.phys_world
        for sun in self.sky.suns:
            sun.hide_render = True

    # ---------- rain and snow ----------
    def _particles(self, rng, kind, density, wind):
        """Camera-facing quads inside the view between 1.5 and 30 m: rain streaks or snow flakes."""
        cam = self.cam
        half_h = cam.data.angle / 2
        half_v = math.atan(math.tan(half_h) * self.size[1] / self.size[0])
        near, far = 1.5, 30.0
        volume = 4 * math.tan(half_h) * math.tan(half_v) * (far ** 3 - near ** 3) / 3
        count = int(min(120000, volume * density))
        g = np.random.default_rng(rng.randrange(2 ** 31))
        depth = (near ** 3 + g.random(count) * (far ** 3 - near ** 3)) ** (1 / 3)      # uniform in volume
        x = (g.random(count) * 2 - 1) * np.tan(half_h * 1.1) * depth
        y = (g.random(count) * 2 - 1) * np.tan(half_v * 1.1) * depth
        local = np.stack([x, y, -depth], 1)
        m = np.array(cam.matrix_world)
        centres = local @ m[:3, :3].T + m[:3, 3]
        if kind == "rain":
            fall = np.array([wind[0], wind[1], -1.0]); fall /= np.linalg.norm(fall)
            length, width = g.uniform(0.08, 0.22, count), g.uniform(0.003, 0.006, count)
        else:
            fall = np.array([wind[0] * 0.5, wind[1] * 0.5, -1.0]); fall /= np.linalg.norm(fall)
            length, width = g.uniform(0.015, 0.04, count), g.uniform(0.010, 0.020, count)
        to_cam = np.array(cam.location)[None] - centres
        side = np.cross(np.broadcast_to(fall, centres.shape), to_cam)
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        a = fall[None] * (length / 2)[:, None]
        b = side * (width / 2)[:, None]
        verts = np.stack([centres - a - b, centres - a + b, centres + a + b, centres + a - b], 1).reshape(-1, 3)
        mesh = bpy.data.meshes.new(f"weather_{kind}")
        mesh.vertices.add(len(verts))
        mesh.vertices.foreach_set("co", verts.astype(np.float32).ravel())
        mesh.loops.add(count * 4)
        mesh.loops.foreach_set("vertex_index", np.arange(count * 4, dtype=np.int32))
        mesh.polygons.add(count)
        mesh.polygons.foreach_set("loop_start", np.arange(0, count * 4, 4, dtype=np.int32))
        mesh.update()
        obj = bpy.data.objects.new(f"weather_{kind}", mesh)
        obj.visible_shadow = False
        obj.visible_diffuse = obj.visible_glossy = obj.visible_transmission = False
        mesh.materials.append(self._material(kind))
        self.scene.collection.objects.link(obj)
        self.particles = obj
        return count

    def refresh_particles(self, rng):
        """Draw the streaks or flakes anew around the camera where it is now (video: one draw per frame)."""
        if not self.particles:
            return
        mesh = self.particles.data
        bpy.data.objects.remove(self.particles)
        bpy.data.meshes.remove(mesh)
        self.particles = None
        self._particles(rng, *self.particle_args)

    def _material(self, kind):
        name = f"weather_{kind}_mat"
        if name in bpy.data.materials:
            return bpy.data.materials[name]
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        mix = nodes.new("ShaderNodeMixShader")
        clear = nodes.new("ShaderNodeBsdfTransparent")
        if kind == "rain":                                   # drops refract the bright sky: a faint light streak
            look = nodes.new("ShaderNodeEmission")
            look.inputs["Strength"].default_value = 1.0
            self.rain_emission = look
            mix.inputs["Fac"].default_value = 0.25
        else:                                                # flakes: white and lit like the ground
            look = nodes.new("ShaderNodeBsdfDiffuse")
            look.inputs["Color"].default_value = (0.9, 0.9, 0.92, 1)
            mix.inputs["Fac"].default_value = 0.85
        links.new(clear.outputs[0], mix.inputs[1])
        links.new(look.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out.inputs["Surface"])
        return mat

    # ---------- per still ----------
    def pick(self, rng, mode):
        if mode in KINDS:
            return mode
        names = list(KINDS)
        return rng.choices(names, [KINDS[k] for k in names])[0]

    def apply(self, kind, rng, sky_name, sun_az, split="train"):
        """Set up weather `kind` for this still (after the camera is aimed and the Poly Haven sky chosen)."""
        self.kind = kind
        use = "testing" if split == "test" else "training"
        meta = {"kind": kind, "beta_per_m": 0.0}
        if kind in PHYSICAL_SKY:
            hdris = weather_pool("dawn_dusk", use) if kind == "dawn_dusk" else []
            if hdris and rng.random() < 0.5:                 # a real sunrise or sunset sky, half the time
                name = rng.choice(hdris)
                elevation = self.sky.use(name, sun_az)
                meta.update({"sun_elevation": elevation, "sky": name})
            else:
                elevation = rng.uniform(2, 10) if kind == "dawn_dusk" else rng.uniform(55, 72)
                strength = 0.08
                self._physical_sky(elevation, sun_az, strength)
                meta.update({"sun_elevation": round(elevation, 1), "sky": "physical (multiple scattering)", "sky_strength": strength})
            self._fog(0.0, (1, 1, 1))
            return meta
        if kind in ("haze", "fog") and rng.random() < 0.5:   # a real misty sky, half the time
            sky_name = rng.choice(weather_pool("misty", use))
            self.sky.use(sky_name, sun_az)
        meta["sky"] = sky_name
        beta = {"clear": 0.0, "haze": rng.uniform(0.002, 0.008), "fog": rng.uniform(0.015, 0.06),
                "rain": rng.uniform(0.004, 0.015), "snow": rng.uniform(0.005, 0.02)}[kind]
        colour = self.horizon_colour(sky_name)
        self._fog(beta, colour)
        meta.update({"beta_per_m": round(beta, 4), "visibility_m": round(2.996 / beta) if beta else None,
                     "air_light": [round(c, 3) for c in colour]})
        if self.volumes_hidden:
            meta["scene_volumes_hidden"] = [o.name for o in self.volumes]
        if kind in ("rain", "snow"):
            wind = (rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25))
            density = rng.uniform(2.0, 8.0) if kind == "rain" else rng.uniform(6.0, 20.0)
            count = self._particles(rng, kind, density, wind)
            self.particle_args = (kind, density, wind)
            if kind == "rain":
                self.rain_emission.inputs["Color"].default_value = (*[min(1.0, c * 1.4) for c in colour], 1)
                dark, rough = rng.uniform(0.55, 0.75), rng.uniform(0.25, 0.5)
                n = self._weather_materials("wet", dark=dark, rough=rough)
                meta.update({"wet_darken": round(dark, 2), "wet_roughness_scale": round(rough, 2), "materials_changed": n})
            else:
                cover = rng.uniform(0.3, 0.9)
                n = self._weather_materials("snow", cover=cover)
                meta.update({"snow_cover": round(cover, 2), "materials_changed": n})
            meta.update({"particles": count, "per_m3": round(density, 2), "wind": [round(w, 2) for w in wind]})
        return meta

    # ---------- wet and snowy surfaces ----------
    def _scenery_materials(self):
        """Materials of everything but people, weather streaks and the identification pass."""
        person_mats = {m for o in bpy.data.objects if o.get("person") is not None and o.type == "MESH" for m in o.data.materials if m}
        return [m for m in bpy.data.materials if m.use_nodes and m.node_tree and m not in person_mats
                and not m.name.startswith(("weather_", "_id_"))]

    def _weather_materials(self, mode, dark=0.65, rough=0.35, cover=0.6):
        """Wet: every Principled surface darker and glossier. Snow: white on upward-facing surfaces, patchy by noise,
        `cover` the share. Every change is recorded and undone in clear()."""
        changed = 0
        for mat in self._scenery_materials():
            nt = mat.node_tree
            for bsdf in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                base, rgh = bsdf.inputs["Base Color"], bsdf.inputs["Roughness"]
                made, links, values = [], [], []
                src = base.links[0].from_socket if base.is_linked else None
                mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; made.append(mix)
                if src:
                    nt.links.new(src, mix.inputs[6]); links.append((src, base))
                else:
                    mix.inputs[6].default_value = base.default_value[:]
                if mode == "wet":
                    mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
                    mix.inputs[7].default_value = (dark, dark, dark, 1.0)
                else:
                    mix.inputs[7].default_value = (0.82, 0.84, 0.88, 1.0)
                    geo = nt.nodes.new("ShaderNodeNewGeometry")
                    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
                    up = nt.nodes.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = 0.55; up.inputs["From Max"].default_value = 0.85
                    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.5
                    patch = nt.nodes.new("ShaderNodeMapRange")
                    patch.inputs["From Min"].default_value = 0.65 - 0.3 * cover; patch.inputs["From Max"].default_value = 0.75 - 0.3 * cover
                    both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"
                    made += [geo, sep, up, noise, patch, both]
                    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
                    nt.links.new(sep.outputs["Z"], up.inputs["Value"])
                    nt.links.new(noise.outputs["Fac"], patch.inputs["Value"])
                    nt.links.new(up.outputs["Result"], both.inputs[0])
                    nt.links.new(patch.outputs["Result"], both.inputs[1])
                    nt.links.new(both.outputs[0], mix.inputs["Factor"])
                nt.links.new(mix.outputs[2], base)
                if rgh.is_linked:
                    rsrc = rgh.links[0].from_socket
                    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY" if mode == "wet" else "MAXIMUM"
                    m2.inputs[1].default_value = rough if mode == "wet" else 0.0
                    made.append(m2); links.append((rsrc, rgh))
                    nt.links.new(rsrc, m2.inputs[0]); nt.links.new(m2.outputs[0], rgh)
                else:
                    values.append((rgh, rgh.default_value))
                    rgh.default_value = rgh.default_value * rough if mode == "wet" else rgh.default_value
                if not src:
                    values.append((base, tuple(base.default_value)))
                self.undo.append((nt, made, links, values))
                changed += 1
        return changed

    def _undo_materials(self):
        for nt, made, links, values in reversed(self.undo):
            for n in made:
                nt.nodes.remove(n)
            for src, dst in links:
                nt.links.new(src, dst)
            for sock, v in values:
                sock.default_value = v
        self.undo = []

    # ---------- camera effects, baked into the saved still ----------
    def camera_effects(self, path, rng):
        """Motion blur along a random direction, sensor noise and JPEG compression, each on a share of stills.
        Applied to the saved image (display values), recorded in the still's meta. Labels come from the separate
        identification pass, so they are not blurred."""
        meta = {}
        blur = rng.uniform(2, 10) if rng.random() < 0.4 else 0.0
        sigma = rng.uniform(1.0, 5.0) if rng.random() < 0.5 else 0.0
        quality = rng.randint(35, 85) if rng.random() < 0.5 else 0
        if not (blur or sigma or quality):
            return {"none": True}
        img = bpy.data.images.load(str(path), check_existing=False)
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        rgb = px[..., :3].copy()
        if blur:
            angle = rng.uniform(0, math.pi)
            steps = max(2, int(round(blur)))
            acc = np.zeros_like(rgb)
            for k in range(steps):
                t = (k / (steps - 1) - 0.5) * blur
                dx, dy = int(round(t * math.cos(angle))), int(round(t * math.sin(angle)))
                acc += np.roll(np.roll(rgb, dy, 0), dx, 1)
            rgb = acc / steps
            meta.update({"motion_blur_px": round(blur, 1), "motion_blur_deg": round(math.degrees(angle), 1)})
        if sigma:
            g = np.random.default_rng(rng.randrange(2 ** 31))
            shot = g.normal(0, 1, rgb.shape).astype(np.float32) * np.sqrt(np.clip(rgb, 0, 1)) * (sigma / 255) * 2.0
            rgb = rgb + shot + g.normal(0, sigma / 255 * 0.5, rgb.shape).astype(np.float32)
            meta["noise_sigma_255"] = round(sigma, 1)
        px[..., :3] = np.clip(rgb, 0, 1)
        img.pixels.foreach_set(px.ravel())
        if quality:
            tmp = path.with_suffix(".tmp.jpg")
            img.file_format = "JPEG"
            img.save(filepath=str(tmp), quality=quality)
            bpy.data.images.remove(img)
            img = bpy.data.images.load(str(tmp), check_existing=False)
            img.pixels.foreach_get(px.ravel())
            meta["jpeg_quality"] = quality
        img.file_format = "PNG"
        img.save(filepath=str(path))
        bpy.data.images.remove(img)
        if quality:
            tmp.unlink(missing_ok=True)
        return meta

    def transmittance(self, distance_m, meta):
        return round(math.exp(-meta.get("beta_per_m", 0.0) * distance_m), 3)

    @contextmanager
    def suspended(self):
        """No fog and no streaks or flakes during the identification pass (fog set to 0; the compositor stays on)."""
        beta = self.beta_node.inputs[1].default_value
        self.beta_node.inputs[1].default_value = 0.0
        if self.particles:
            self.particles.hide_render = True
        try:
            yield
        finally:
            self.beta_node.inputs[1].default_value = beta
            if self.particles:
                self.particles.hide_render = False

    def clear(self):
        self.beta_node.inputs[1].default_value = 0.0
        self._hide_volumes(False)
        if self.particles:
            mesh = self.particles.data
            bpy.data.objects.remove(self.particles)
            bpy.data.meshes.remove(mesh)
            self.particles = None
        self._undo_materials()
        if self.scene.world == self.phys_world:
            self.sky.restore()
        self.kind = "clear"
