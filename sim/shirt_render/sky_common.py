"""Poly Haven skies (HDRI) for any Blender scene: light kinds, held-out skies, and turning a sky so its sun stands where wanted.

Skies are in sim/environments/polyhaven/hdris (fetch_polyhaven.py). Light on the ground and sun position were measured
2026-12-03 from the 4k files (horizontal irradiance in the file's units, sun elevation, image azimuth of the sun).
Each sky is scaled to the same light on the ground (GROUND_LIGHT), as a camera's auto-exposure would.
Held-out skies are for test sets only, never training renders.
"""
import math
from pathlib import Path

import bpy

POLYHAVEN = Path(__file__).resolve().parent.parent / "environments" / "polyhaven"
SKIES = {"meadow_2": (5.22, 26.9, 215.9), "autumn_field": (5.06, 29.0, 216.2), "autumn_park": (4.41, 33.9, 215.9),
         "kloofendal_48d_partly_cloudy_puresky": (4.79, 48.0, 214.1), "rural_asphalt_road": (5.58, 45.5, 215.9),
         "overcast_soil_puresky": (4.67, 34.6, 168.0), "kloofendal_overcast_puresky": (4.03, 23.0, 209.2),
         "mud_road_puresky": (1.80, 61.3, 91.8), "lythwood_field": (7.95, 14.9, 313.2), "tiergarten": (5.90, 44.8, 307.3),
         "cannon": (2.94, 52.9, 148.0),
         # weather skies, downloaded and measured 2026-12-04 the same way (checked: meadow_2 5.21 / 27.0 / 216.2)
         "misty_dawn": (3.04, 1.0, 329.8), "kloofendal_28d_misty_puresky": (4.21, 28.5, 169.1),
         "kloofendal_misty_morning": (3.81, 44.3, 222.5), "misty_farm_road": (3.83, 45.1, 214.1), "misty_pines": (8.04, 83.5, 343.9),
         "evening_field": (4.11, 9.5, 217.7), "golf_course_sunrise": (3.35, 6.3, 211.7), "quarry_cloudy": (3.93, 61.1, 267.7)}
LIGHT = {"sun": ["kloofendal_48d_partly_cloudy_puresky", "rural_asphalt_road"],            # sun 45-48 degrees up
         "low_sun": ["meadow_2", "autumn_field", "autumn_park"],                           # sun 27-34 degrees up
         "overcast": ["overcast_soil_puresky", "kloofendal_overcast_puresky", "mud_road_puresky", "lythwood_field",
                      "tiergarten", "cannon"]}
HELD_OUT = {"rural_asphalt_road", "autumn_park", "tiergarten"}       # one of each kind, for test sets only
# Used only by weather.py (env_render.py --weather), so version 3's sky choices are unchanged. One of each held out for tests.
WEATHER_SKIES = {"misty": ["kloofendal_28d_misty_puresky", "kloofendal_misty_morning", "misty_pines", "misty_farm_road"],
                 "dawn_dusk": ["misty_dawn", "evening_field", "golf_course_sunrise"],
                 "cloudy": ["quarry_cloudy"]}
WEATHER_HELD_OUT = {"misty_farm_road", "golf_course_sunrise"}
GROUND_LIGHT = 3.8


def kind_of(name):
    return next((k for k, names in LIGHT.items() if name in names), None) or next(k for k, n in WEATHER_SKIES.items() if name in n)


def weather_pool(group, use):
    """Weather skies of one group for 'training' or 'testing'."""
    return [n for n in WEATHER_SKIES[group] if (n in WEATHER_HELD_OUT) == (use == "testing")]


def pool(kind, use):
    """Skies of one light kind ('sun', 'low_sun', 'overcast') for 'training' or 'testing'."""
    names = LIGHT[kind]
    return [n for n in names if (n in HELD_OUT) == (use == "testing")]


def rotation_for(sun_u, azimuth):
    """Z rotation that puts a sky's sun (image azimuth sun_u, degrees) at a world azimuth (degrees; 0 = sun toward -Y,
    90 = +X). Blender reads direction d at u = 0.5 - atan2(d.y, d.x) / 2pi, after the mapping turns d."""
    have = (0.5 - sun_u / 360) * 2 * math.pi
    want = math.atan2(-math.cos(math.radians(azimuth)), math.sin(math.radians(azimuth)))
    return have - want


class Sky:
    """A world of its own holding a Poly Haven sky; switch() swaps it in and hides the scene's own sun lamps."""

    def __init__(self, scene):
        self.scene, self.own_world = scene, scene.world
        self.world = bpy.data.worlds.new("polyhaven_sky")
        self.world.use_nodes = True
        nodes, links = self.world.node_tree.nodes, self.world.node_tree.links
        self.background = nodes["Background"]
        self.env, mapping, coord = nodes.new("ShaderNodeTexEnvironment"), nodes.new("ShaderNodeMapping"), nodes.new("ShaderNodeTexCoord")
        links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
        links.new(mapping.outputs["Vector"], self.env.inputs["Vector"])
        links.new(self.env.outputs["Color"], self.background.inputs["Color"])
        self.mapping = mapping
        self.suns = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN" and not o.hide_render]
        self.images = {}

    def use(self, name, azimuth):
        """Light the scene with sky `name`, its sun turned to `azimuth`. Returns the sun's elevation."""
        if name not in self.images:
            self.images[name] = bpy.data.images.load(str(POLYHAVEN / "hdris" / f"{name}_4k.hdr"), check_existing=True)
        light, elevation, sun_u = SKIES[name]
        self.env.image = self.images[name]
        self.background.inputs["Strength"].default_value = GROUND_LIGHT / light
        self.mapping.inputs["Rotation"].default_value = (0, 0, rotation_for(sun_u, azimuth))
        self.scene.world = self.world
        for sun in self.suns:
            sun.hide_render = True
        return elevation

    def restore(self):
        self.scene.world = self.own_world
        for sun in self.suns:
            sun.hide_render = False
