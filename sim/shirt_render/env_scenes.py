"""Per-scene settings found with probe_env.py: what people stand on and where to look for spots."""
SCENES = {
    # ground: objects a person may stand on; x, y, z: search box in metres; open_sky: reject anything overhead
    # gap: nothing may cross the legs higher than this above the ground (grass and snow need more than paving)
    # daylight: replace the scene's own sky with a daytime sky and sun
    # match: False where ray casts against the full render density are too slow (grassland: 454 s an image)
    "pine_ridge":     {"use": "training", "ground": ["Plane"], "x": (-16, 17), "y": (-21, 20), "z": (-1.0, 3.0),
                       "open_sky": False, "gap": 0.5, "daylight": False, "match": True},
    "grassland":      {"use": "training", "ground": ["Plane"], "x": (-45, 45), "y": (-45, 45), "z": (-5.0, 11.0),
                       "open_sky": False, "gap": 0.55, "daylight": False, "match": False},
    "city_day":       {"use": "training", "ground": ["BASE"], "x": (-70, 75), "y": (-55, 55), "z": (-0.5, 1.8),
                       "open_sky": True, "gap": 0.12, "daylight": True, "match": True},   # saved at dusk
    # grass_trees is parts only: env_compose.py builds the lawn, and its tufts stay out of ray casts (mask check covers them)
    "grass_trees":    {"use": "training", "ground": ["grass_system_lowpoly"], "x": (-15, 15), "y": (-15, 15), "z": (-0.2, 0.2),
                       "open_sky": False, "gap": 0.2, "daylight": True, "match": False, "compose": "grass_trees"},
    "summer_garden":  {"use": "testing", "ground": ["Plane.023"], "x": (-45, -5), "y": (-35, 30), "z": (-2.0, 3.0),
                       "open_sky": False, "gap": 0.55, "daylight": False, "match": True},
    "winter_forest":  {"use": "testing", "ground": ["Plane"], "x": (-25, 25), "y": (-20, 30), "z": (-3.0, 3.0),
                       "open_sky": False, "gap": 0.3, "daylight": False, "match": True},
    "desert_highway": {"use": "testing", "ground": ["Plane.423"], "x": (14, 68), "y": (-61, -5), "z": (7.6, 8.2),
                       "open_sky": True, "gap": 0.1, "daylight": False, "match": True},
    # version 3.2 composed places (env_compose_v32.py), built in memory from the Grass and trees file ("file") with parts
    # appended from City; the test yard uses City buildings the training yards never show
    "yard":           {"use": "training", "file": "grass_trees", "ground": ["grass_system_lowpoly", "driveway"], "x": (-15, 15),
                       "y": (-15, 15), "z": (-0.2, 0.2), "open_sky": False, "gap": 0.2, "daylight": True, "match": False, "compose": "yard"},
    "yard_test":      {"use": "testing", "file": "grass_trees", "ground": ["grass_system_lowpoly", "driveway"], "x": (-15, 15),
                       "y": (-15, 15), "z": (-0.2, 0.2), "open_sky": False, "gap": 0.2, "daylight": True, "match": False, "compose": "yard_test"},
    "woodland":       {"use": "training", "file": "grass_trees", "ground": ["woodland_floor"], "x": (-14, 14), "y": (-14, 14),
                       "z": (-0.2, 0.2), "open_sky": False, "gap": 0.3, "daylight": True, "match": False, "compose": "woodland"},
    # version 3.3 composed places (env_compose_v33.py): a street edge on a flat verge (training) and its test version with
    # test-yard buildings, Summer Garden trees and the Desert Highway car; a test-only woodland of Summer Garden trees
    "street":         {"use": "training", "file": "grass_trees", "ground": ["street_floor", "street_pavement", "street_road"],
                       "x": (-15, 15), "y": (-15, 15), "z": (-0.2, 0.2), "open_sky": False, "gap": 0.15, "daylight": True,
                       "match": False, "compose": "street"},
    "street_test":    {"use": "testing", "file": "grass_trees", "ground": ["street_floor", "street_pavement", "street_road"],
                       "x": (-15, 15), "y": (-15, 15), "z": (-0.2, 0.2), "open_sky": False, "gap": 0.15, "daylight": True,
                       "match": False, "compose": "street_test"},
    "woodland_test":  {"use": "testing", "file": "grass_trees", "ground": ["woodland_floor"], "x": (-14, 14), "y": (-14, 14),
                       "z": (-0.2, 0.2), "open_sky": False, "gap": 0.3, "daylight": True, "match": False, "compose": "woodland_test"},
}
