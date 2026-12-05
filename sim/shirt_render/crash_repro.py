"""Find what makes Blender crash in the Grass and trees scene: render it again and again, changing one thing each time.

    blender --background --disable-autoexec ../environments/grass_trees/scene.blend --python crash_repro.py -- MODE N OUT_DIR

The scene is composed as env_render.py does it (env_compose.grass_trees), with a Poly Haven sky and Cycles set up the same
way (persistent data on unless --no-persistent), but no people. Every render moves the camera a little (so the renderer
re-syncs). MODE adds one change between renders:
  base        nothing else
  passes      alternate the settings a still cycles through: exposure preview (25%, 8 samples, no denoise), the image
              (100%, 32 samples, denoise), identification pass (1 sample, filter 0.01, transparent film, RGBA, Standard)
  compositor  the weather fog compositor switched on and off
  particles   the rain streak object created and deleted
  materials   the wet-surface material nodes added and removed on every scenery material
  images      an image loaded, its pixels changed, saved as JPEG, reloaded and saved as PNG (camera effects)
  all         all of the above
  fog_const   the compositor stays on for every render; only the fog strength changes (0 or 0.03)
Prints RENDER <i> ok after each render; a crash ends the process early (check the exit code and the count).
"""
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

from env_common import aim, new_camera, render_to, setup_cycles  # noqa: E402
from env_compose import COMPOSE  # noqa: E402
from sky_common import Sky  # noqa: E402
from weather import Weather  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
mode, n, out = argv[0], int(argv[1]), Path(argv[2])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
COMPOSE["grass_trees"]()
sky = Sky(scene)
setup_cycles(32, 768, 432)
if "--no-persistent" in argv:
    scene.render.use_persistent_data = False
scene.view_settings.view_transform = "AgX"
cam = new_camera("repro_cam")
scene.camera = cam
weather = Weather(scene, cam, sky, 768, 432)
sky.use("overcast_soil_puresky", 40.0)
rng = random.Random(5)
modes = {"passes", "compositor", "particles", "materials", "images"} if mode == "all" else {mode}
if mode == "fog_const":
    scene.render.use_compositing = True


def set_still():
    scene.render.resolution_percentage, scene.cycles.samples, scene.cycles.use_denoising = 100, 32, True
    scene.cycles.filter_width, scene.render.film_transparent = 1.5, False
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "AgX"


for i in range(n):
    t = time.time()
    a = rng.uniform(0, 6.28)
    aim(cam, (12 * np.cos(a), 12 * np.sin(a), rng.uniform(3, 8)), (0, 0, 1.0))
    set_still()
    if mode == "fog_const":
        weather.beta_node.inputs[1].default_value = -(0.03 if i % 2 == 0 else 0.0)
        weather.air_node.outputs["Color"].default_value = (*weather.horizon_colour("overcast_soil_puresky"), 1.0)
    if "compositor" in modes:
        weather._fog(0.03 if i % 2 == 0 else 0.0, weather.horizon_colour("overcast_soil_puresky"))
    if "particles" in modes:
        weather._particles(rng, "rain", 3.0, (0.1, 0.0))
    if "materials" in modes:
        weather._weather_materials("wet", dark=0.6, rough=0.4)
    if "passes" in modes:
        stage = i % 3
        if stage == 0:
            scene.render.resolution_percentage, scene.cycles.samples, scene.cycles.use_denoising = 25, 8, False
        elif stage == 2:
            scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.filter_width = 1, False, 0.01
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.view_settings.view_transform = "Standard"
    path = out / f"r_{i:03d}.png"
    render_to(path)
    if "images" in modes:
        img = bpy.data.images.load(str(path), check_existing=False)
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        img.pixels.foreach_set(np.clip(px * 0.98, 0, 1))
        img.file_format = "JPEG"
        img.save(filepath=str(out / "tmp.jpg"), quality=60)
        bpy.data.images.remove(img)
        img = bpy.data.images.load(str(out / "tmp.jpg"), check_existing=False)
        img.file_format = "PNG"
        img.save(filepath=str(path))
        bpy.data.images.remove(img)
    if modes & {"particles", "materials", "compositor"}:
        weather.clear()
        scene.world = sky.world
    print(f"RENDER {i} ok {time.time() - t:.1f}s", flush=True)
print("REPRO_DONE", mode, n, flush=True)
