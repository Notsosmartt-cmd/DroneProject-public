"""Read the owner's Google Earth boundaries into a local site file, a set-in patrol route and PX4 geofences
(docs/SIM_PLAN.md phase 10, step 1).

    python -I tools/kml_site.py [--kml FILE] [--setin 3] [--route-alt 5] [--launch E,N] [--check]

Input:  sources/downloads/boundaries/DroneBoundaries.kml (two polygons: Base4Drone, the house area, and
        Forest4Drone, the forest area).
Output, all in sources/downloads/boundaries/ (git-ignored: these files locate the house):
  site.json             launch point, both polygons in local metres about it, the placeholder house block, the
                        tree list (empty until the survey), the patrol route, and the figures below
  route_house.json      the set-in patrol route in the route format the node's route mode reads
  geofence_house.plan   QGroundControl plan file: the house area as one inclusion fence
  geofence_site.plan    the same with the forest area and a corridor joining the two, for the crossing flights
Never copy coordinates from these files into anything in git, the docs, the wiki or a committed log. The script
prints sizes and distances only.

Local frame: x east, y north, metres, origin at the launch point (the same axes as a Gazebo world, whose x is east
and y north). Latitude and longitude go to local metres on the WGS84 ellipsoid's tangent plane at the launch point
(meridian and prime-vertical radii there); over 100 m that is within millimetres. --check compares every distance
with one computed straight from latitude and longitude (Vincenty's formula on WGS84), so a projection error shows.

Launch point: the KML has none. Unless --launch is given (metres east and north of the house area's centroid), it is
the spot in the house area farthest from both the area's edge and the placeholder house block, searched on a 0.25 m
grid. That puts it in the widest open part of the yard. It moves when the house is measured, and with it the origin.

House block: NOT MEASURED. A placeholder box at the house area's centroid, turned to the area's longest side,
HOUSE_PLACEHOLDER below. Replace it with the taped footprint and roof height (SIM_PLAN phase 10 step 2).

Patrol route: the house area's edge moved in by --setin metres (default 3, a choice: a few metres of GPS error is
an estimate, phase 11 step 3 measures the real track error and replaces it), corners mitred, flown anticlockwise
from the corner nearest the launch point, at --route-alt metres above the launch point (default 5, a choice).
"""
import argparse
import json
import math
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FOLDER = REPO / "sources" / "downloads" / "boundaries"
KML_NS = {"k": "http://www.opengis.net/kml/2.2"}
NAMES = {"Base4Drone": "house_area", "Forest4Drone": "forest_area"}

# Placeholder house block: footprint and roof height are NOT measured (tape them; SIM_PLAN phase 10 step 2).
HOUSE_PLACEHOLDER = {"length_m": 12.0, "width_m": 9.0, "roof_m": 7.0}

WGS84_A = 6378137.0
WGS84_F = 1 / 298.257223563
WGS84_E2 = WGS84_F * (2 - WGS84_F)


# ---------- geodesy ----------
def radii(lat_deg):
    """Meridian and prime-vertical radii of curvature (metres) at a latitude."""
    s = math.sin(math.radians(lat_deg))
    w = math.sqrt(1 - WGS84_E2 * s * s)
    return WGS84_A * (1 - WGS84_E2) / w ** 3, WGS84_A / w


def to_local(lat, lon, lat0, lon0):
    m, n = radii(lat0)
    return math.radians(lon - lon0) * n * math.cos(math.radians(lat0)), math.radians(lat - lat0) * m


def to_geo(x, y, lat0, lon0):
    m, n = radii(lat0)
    return lat0 + math.degrees(y / m), lon0 + math.degrees(x / (n * math.cos(math.radians(lat0))))


def vincenty(lat1, lon1, lat2, lon2):
    """Distance in metres between two points on the WGS84 ellipsoid (Vincenty's inverse formula)."""
    if lat1 == lat2 and lon1 == lon2:
        return 0.0
    a, f = WGS84_A, WGS84_F
    b = a * (1 - f)
    big_l = math.radians(lon2 - lon1)
    u1, u2 = math.atan((1 - f) * math.tan(math.radians(lat1))), math.atan((1 - f) * math.tan(math.radians(lat2)))
    su1, cu1, su2, cu2 = math.sin(u1), math.cos(u1), math.sin(u2), math.cos(u2)
    lam = big_l
    for _ in range(200):
        sl, cl = math.sin(lam), math.cos(lam)
        ss = math.hypot(cu2 * sl, cu1 * su2 - su1 * cu2 * cl)
        cs = su1 * su2 + cu1 * cu2 * cl
        sigma = math.atan2(ss, cs)
        sa = cu1 * cu2 * sl / ss
        c2a = 1 - sa * sa
        c2sm = cs - 2 * su1 * su2 / c2a if c2a else 0.0
        c = f / 16 * c2a * (4 + f * (4 - 3 * c2a))
        prev, lam = lam, big_l + (1 - c) * f * sa * (sigma + c * ss * (c2sm + c * cs * (-1 + 2 * c2sm * c2sm)))
        if abs(lam - prev) < 1e-13:
            break
    u_sq = c2a * (a * a - b * b) / (b * b)
    big_a = 1 + u_sq / 16384 * (4096 + u_sq * (-768 + u_sq * (320 - 175 * u_sq)))
    big_b = u_sq / 1024 * (256 + u_sq * (-128 + u_sq * (74 - 47 * u_sq)))
    ds = big_b * ss * (c2sm + big_b / 4 * (cs * (-1 + 2 * c2sm * c2sm) - big_b / 6 * c2sm * (-3 + 4 * ss * ss) * (-3 + 4 * c2sm * c2sm)))
    return b * big_a * (sigma - ds)


# ---------- plane geometry (local metres) ----------
def area_signed(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))) / 2


def centroid(poly):
    a = area_signed(poly)
    cx = cy = 0.0
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        k = x0 * y1 - x1 * y0
        cx += (x0 + x1) * k
        cy += (y0 + y1) * k
    return cx / (6 * a), cy / (6 * a)


def edges(poly):
    return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]


def perimeter(poly):
    return sum(math.dist(a, b) for a, b in edges(poly))


def point_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    q = (a[0] + t * dx, a[1] + t * dy)
    return math.dist(p, q), q


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def segs_cross(a, b, c, d):
    return (_cross(a, b, c) * _cross(a, b, d) < 0) and (_cross(c, d, a) * _cross(c, d, b) < 0)


def seg_seg(a, b, c, d):
    """Shortest distance between two segments and the closest points (on the first, on the second)."""
    if segs_cross(a, b, c, d):
        return 0.0, a, a
    best = None
    for p, (s, e), first in ((a, (c, d), True), (b, (c, d), True), (c, (a, b), False), (d, (a, b), False)):
        dist, q = point_seg(p, s, e)
        if best is None or dist < best[0]:
            best = (dist, p, q) if first else (dist, q, p)
    return best


def inside(poly, p):
    x, y, c = p[0], p[1], False
    for (x0, y0), (x1, y1) in edges(poly):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def dist_to_edge(poly, p):
    return min(point_seg(p, a, b)[0] for a, b in edges(poly))


def narrowest(poly):
    """Narrowest part: the shortest distance between two edges that do not share a corner."""
    es, n, best = edges(poly), len(poly), math.inf
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            best = min(best, seg_seg(*es[i], *es[j])[0])
    return best


def extent(poly):
    """Smallest rotated rectangle round the polygon (it is one of the edge directions): (long side, short side, angle)."""
    best = None
    for a, b in edges(poly):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        c, s = math.cos(ang), math.sin(ang)
        us = [p[0] * c + p[1] * s for p in poly]
        vs = [-p[0] * s + p[1] * c for p in poly]
        w, h = max(us) - min(us), max(vs) - min(vs)
        if best is None or w * h < best[0] * best[1]:
            best = (w, h, ang)
    w, h, ang = best
    return (w, h, ang) if w >= h else (h, w, ang + math.pi / 2)


def poly_gap(p, q):
    best = None
    for a, b in edges(p):
        for c, d in edges(q):
            r = seg_seg(a, b, c, d)
            if best is None or r[0] < best[0]:
                best = r
    return best


def offset_inward(poly, d):
    """The polygon (anticlockwise) with every edge moved in by d, corners mitred."""
    n, lines = len(poly), []
    for a, b in edges(poly):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L                      # left of the edge = inside for an anticlockwise ring
        lines.append(((a[0] + nx * d, a[1] + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) < 1e-9:                           # straight on: no corner here
            out.append(p2)
            continue
        t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
        out.append((p1[0] + t * d1[0], p1[1] + t * d1[1]))
    return out


def rect(cx, cy, length, width, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + a * length / 2 * c - b * width / 2 * s, cy + a * length / 2 * s + b * width / 2 * c)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def dist_to_rect(r, p):
    return 0.0 if inside(r, p) else dist_to_edge(r, p)


# ---------- KML ----------
def read_kml(path):
    """{name: [(lat, lon), ...]} for each named polygon as in the file, and the number of points in each ring."""
    root = ET.parse(path).getroot()
    out, raw = {}, {}
    for pm in root.iter("{http://www.opengis.net/kml/2.2}Placemark"):
        name = pm.findtext("k:name", default="", namespaces=KML_NS).strip()
        coords = pm.find(".//k:Polygon/k:outerBoundaryIs/k:LinearRing/k:coordinates", KML_NS)
        if coords is None or name not in NAMES:
            continue
        pts = []
        for tup in coords.text.split():
            lon, lat = (float(v) for v in tup.split(",")[:2])
            pts.append((lat, lon))
        raw[NAMES[name]] = len(pts)
        out[NAMES[name]] = pts
    missing = set(NAMES.values()) - set(out)
    if missing:
        raise SystemExit(f"{path.name}: no polygon for {sorted(missing)} (looked for placemarks named {sorted(NAMES)})")
    return out, raw


def clean(local):
    """Drop the closing point, merge corners under 0.05 m apart, drop corners within 0.01 m of the line through
    their neighbours (none in the owner's file: its straightest corner is 0.049 m off), make the ring anticlockwise."""
    pts = list(local)
    if len(pts) > 1 and math.dist(pts[0], pts[-1]) < 0.05:
        pts.pop()
    merged = []
    for p in pts:
        if not merged or math.dist(p, merged[-1]) >= 0.05:
            merged.append(p)
    if len(merged) > 1 and math.dist(merged[0], merged[-1]) < 0.05:
        merged.pop()
    changed = True
    while changed and len(merged) > 3:
        changed = False
        for i in range(len(merged)):
            a, p, b = merged[i - 1], merged[i], merged[(i + 1) % len(merged)]
            if point_seg(p, a, b)[0] < 0.01:
                merged.pop(i)
                changed = True
                break
    if area_signed(merged) < 0:
        merged.reverse()
    return merged


# ---------- the site ----------
def build(kml, setin, route_alt, launch_arg):
    geo, raw = read_kml(kml)
    # Step 1: a temporary frame at the mean of the house corners, to place the house block and pick the launch point
    lat_t = sum(p[0] for p in geo["house_area"]) / len(geo["house_area"])
    lon_t = sum(p[1] for p in geo["house_area"]) / len(geo["house_area"])
    tmp = {k: clean([to_local(la, lo, lat_t, lon_t) for la, lo in v]) for k, v in geo.items()}
    house = tmp["house_area"]
    hc = centroid(house)
    long_edge = max(edges(house), key=lambda e: math.dist(*e))
    hang = math.atan2(long_edge[1][1] - long_edge[0][1], long_edge[1][0] - long_edge[0][0])
    block = rect(hc[0], hc[1], HOUSE_PLACEHOLDER["length_m"], HOUSE_PLACEHOLDER["width_m"], hang)
    if launch_arg:
        e, n = (float(v) for v in launch_arg.split(","))
        lp = (hc[0] + e, hc[1] + n)
        if not inside(house, lp) or inside(block, lp):
            raise SystemExit("--launch puts the launch point outside the house area or inside the house block")
        method = f"given on the command line: {e:.1f} m east and {n:.1f} m north of the house area's centroid"
    else:
        xs, ys = [p[0] for p in house], [p[1] for p in house]
        best = None
        x = min(xs)
        while x <= max(xs):
            y = min(ys)
            while y <= max(ys):
                if inside(house, (x, y)):
                    c = min(dist_to_edge(house, (x, y)), dist_to_rect(block, (x, y)))
                    if best is None or c > best[0] + 1e-9:
                        best = (c, (x, y))
                y += 0.25
            x += 0.25
        lp = best[1]
        method = ("the spot in the house area farthest from both its edge and the placeholder house block "
                  f"(0.25 m grid search; {best[0]:.2f} m clear of each)")
    lat0, lon0 = to_geo(lp[0], lp[1], lat_t, lon_t)
    # Step 2: everything again about the launch point
    local = {k: clean([to_local(la, lo, lat0, lon0) for la, lo in v]) for k, v in geo.items()}
    house, forest = local["house_area"], local["forest_area"]
    hc = centroid(house)
    long_edge = max(edges(house), key=lambda e: math.dist(*e))
    hang = math.atan2(long_edge[1][1] - long_edge[0][1], long_edge[1][0] - long_edge[0][0])
    block = rect(hc[0], hc[1], HOUSE_PLACEHOLDER["length_m"], HOUSE_PLACEHOLDER["width_m"], hang)

    route = offset_inward(house, setin)
    start = min(range(len(route)), key=lambda i: math.hypot(*route[i]))
    route = route[start:] + route[:start]

    gap, ph, pf = poly_gap(house, forest)
    site = {
        "made": time.strftime("%Y-%m-%d %H:%M"),
        "source": f"{kml.name} (Google Earth export); made by tools/kml_site.py",
        "privacy": "Locates the owner's house. Keep this file and everything made from it in git-ignored folders; "
                   "never copy its coordinates into the repo, the docs, the wiki or a committed log.",
        "frame": "x east, y north, z up, metres, origin at the launch point (the Gazebo world frame of make_world.py --site)",
        "launch": {"lat": lat0, "lon": lon0, "alt_m": 0.0, "method": method,
                   "note": "KML heights are all 0, so the launch height is 0 and the ground is taken as flat"},
        "polygons": {k: [[round(x, 3), round(y, 3)] for x, y in v] for k, v in local.items()},
        "polygons_geo": {k: [list(to_geo(x, y, lat0, lon0)) for x, y in v] for k, v in local.items()},
        "corners_in_kml": raw,
        "house_block": {"placeholder": True, "measured": False,
                        "note": "NOT MEASURED: placeholder footprint and roof height at the house area's centroid, "
                                "turned to its longest side; replace with the taped house (SIM_PLAN phase 10 step 2)",
                        "x": round(hc[0], 3), "y": round(hc[1], 3), "yaw_deg": round(math.degrees(hang), 2), **HOUSE_PLACEHOLDER,
                        "corners": [[round(x, 3), round(y, 3)] for x, y in block]},
        "trees": [],
        "trees_note": "empty until the tree survey; make_world.py --site --fill SPACING plants random trunks meanwhile",
        "routes": {"house_patrol": {"setin_m": setin, "height_m": route_alt, "closed": True, "direction": "anticlockwise",
                                    "points": [[round(x, 3), round(y, 3)] for x, y in route]}},
        "nearest_points": {"house": [round(ph[0], 3), round(ph[1], 3)], "forest": [round(pf[0], 3), round(pf[1], 3)]},
    }
    site["figures"] = figures(site)
    return site


def figures(site):
    """Sizes and distances in local metres (no coordinates)."""
    house, forest = (site["polygons"][k] for k in ("house_area", "forest_area"))
    out = {}
    for k, poly in (("house_area", house), ("forest_area", forest)):
        L, W, _ = extent(poly)
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        out[k] = {"corners": len(poly), "perimeter_m": round(perimeter(poly), 2), "area_m2": round(area_signed(poly), 1),
                  "sides_m": [round(math.dist(a, b), 2) for a, b in edges(poly)],
                  "extent_east_north_m": [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2)],
                  "smallest_rectangle_m": [round(L, 2), round(W, 2)], "narrowest_m": round(narrowest(poly), 2)}
    hc, fc = centroid(house), centroid(forest)
    hm = (sum(p[0] for p in house) / len(house), sum(p[1] for p in house) / len(house))
    fm = (sum(p[0] for p in forest) / len(forest), sum(p[1] for p in forest) / len(forest))
    gap = poly_gap(house, forest)[0]
    route = site["routes"]["house_patrol"]["points"]
    block = site["house_block"]["corners"]
    out["between"] = {
        "nearest_edges_m": round(gap, 2), "centroids_m": round(math.dist(hc, fc), 2),
        "corner_means_m": round(math.dist(hm, fm), 2),
        "farthest_forest_corner_from_house_centroid_m": round(max(math.dist(hc, p) for p in forest), 2),
        "farthest_forest_corner_from_house_corner_mean_m": round(max(math.dist(hm, p) for p in forest), 2),
        "forest_bearing_from_house_deg": round(math.degrees(math.atan2(fc[0] - hc[0], fc[1] - hc[1])) % 360, 1),
        "overlap": any(inside(house, p) for p in forest) or any(inside(forest, p) for p in house)}
    out["launch"] = {"to_house_edge_m": round(dist_to_edge(house, (0, 0)), 2), "to_house_block_m": round(dist_to_rect(block, (0, 0)), 2),
                     "inside_house_area": inside(house, (0, 0)), "to_forest_edge_m": round(dist_to_edge(forest, (0, 0)), 2)}
    rclear = min(min(point_seg(p, a, b)[0] for p in route for a, b in edges(house)),
                 min(seg_seg(a, b, c, d)[0] for a, b in edges(route) for c, d in edges(house)))
    out["house_patrol"] = {"length_m": round(perimeter(route), 2), "corners": len(route),
                           "least_distance_to_house_area_edge_m": round(rclear, 2),
                           "least_distance_to_house_block_m": round(min(min(dist_to_rect(block, p) for p in route),
                                                                        min(seg_seg(a, b, c, d)[0] for a, b in edges(route) for c, d in edges(block))), 2),
                           "all_inside_house_area": all(inside(house, p) for p in route)}
    return out


def check(site):
    """Distances from latitude and longitude directly (Vincenty) against the local-metre figures."""
    geo = site["polygons_geo"]
    rows = []
    for k in ("house_area", "forest_area"):
        g = geo[k]
        per_geo = sum(vincenty(*g[i], *g[(i + 1) % len(g)]) for i in range(len(g)))
        rows.append((f"{k} perimeter", site["figures"][k]["perimeter_m"], per_geo))
    # nearest edges: both rings densified every 0.25 m in latitude and longitude, closest pair by Vincenty
    def dense(g, step=0.25):
        pts = []
        for i in range(len(g)):
            a, b = g[i], g[(i + 1) % len(g)]
            n = max(1, math.ceil(vincenty(*a, *b) / step))
            pts += [(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n) for j in range(n)]
        return pts
    h, f = dense(geo["house_area"]), dense(geo["forest_area"])
    # narrow the search with the local figure first, then measure the pairs near it
    lat0, lon0 = site["launch"]["lat"], site["launch"]["lon"]
    hl = [to_local(*p, lat0, lon0) for p in h]
    fl = [to_local(*p, lat0, lon0) for p in f]
    gap_local = site["figures"]["between"]["nearest_edges_m"]
    best = math.inf
    for i, p in enumerate(hl):
        for j, q in enumerate(fl):
            if math.dist(p, q) < gap_local + 1.0:
                best = min(best, vincenty(*h[i], *f[j]))
    rows.append(("nearest edges (0.25 m sampling, so up to about 0.1 m long)", gap_local, best))
    return rows


def plan_file(polygons_geo, home):
    """QGroundControl plan file with the given inclusion polygons as the geofence and no mission items."""
    return {
        "fileType": "Plan", "version": 1, "groundStation": "QGroundControl",
        "geoFence": {"version": 2, "circles": [],
                     "polygons": [{"inclusion": True, "version": 1, "polygon": [[la, lo] for la, lo in poly]} for poly in polygons_geo]},
        "mission": {"version": 2, "firmwareType": 12, "vehicleType": 2, "cruiseSpeed": 15, "hoverSpeed": 1.5,
                    "globalPlanAltitudeMode": 1, "items": [], "plannedHomePosition": [home[0], home[1], 0]},
        "rallyPoints": {"version": 2, "points": []},
    }


def corridor(site, width=10.0, into=5.0):
    """A rectangle joining the nearest points of the two areas, `width` across, reaching `into` metres into each."""
    ph, pf = site["nearest_points"]["house"], site["nearest_points"]["forest"]
    L = math.dist(ph, pf)
    ux, uy = (pf[0] - ph[0]) / L, (pf[1] - ph[1]) / L
    cx, cy = (ph[0] + pf[0]) / 2, (ph[1] + pf[1]) / 2
    return rect(cx, cy, L + 2 * into, width, math.atan2(uy, ux))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kml", type=Path, default=FOLDER / "DroneBoundaries.kml")
    ap.add_argument("--setin", type=float, default=3.0, help="patrol route set in from the house area's edge, metres")
    ap.add_argument("--route-alt", type=float, default=5.0, help="patrol height above the launch point, metres")
    ap.add_argument("--launch", help="E,N: launch point in metres east and north of the house area's centroid")
    ap.add_argument("--corridor-width", type=float, default=10.0, help="width of the fence corridor joining the two areas")
    ap.add_argument("--check", action="store_true", help="compare the distances with ones from latitude and longitude")
    a = ap.parse_args()
    site = build(a.kml, a.setin, a.route_alt, a.launch)
    out = a.kml.parent
    lat0, lon0 = site["launch"]["lat"], site["launch"]["lon"]
    cor = corridor(site, a.corridor_width)
    site["geofence"] = {"house": "geofence_house.plan: the house area",
                        "site": f"geofence_site.plan: house area, forest area, and a corridor {a.corridor_width:.0f} m wide joining them",
                        "corridor": [[round(x, 3), round(y, 3)] for x, y in cor],
                        "px4_note": "PX4 counts a position as inside if it is inside any inclusion polygon. The fence has no "
                                    "height: set GF_MAX_VER_DIST, and GF_ACTION for what a breach does."}
    (out / "site.json").write_text(json.dumps(site, indent=1), encoding="utf-8")
    route = site["routes"]["house_patrol"]
    (out / "route_house.json").write_text(json.dumps({
        "made": site["made"], "made_by": "tools/kml_site.py", "world": "site (make_world.py --site)",
        "frame": "Gazebo world: x east, y north, metres, origin at the launch point", "height_m": route["height_m"],
        "closed": True, "points": route["points"]}, indent=1), encoding="utf-8")
    geo = site["polygons_geo"]
    (out / "geofence_house.plan").write_text(json.dumps(plan_file([geo["house_area"]], (lat0, lon0)), indent=1), encoding="utf-8")
    cor_geo = [to_geo(x, y, lat0, lon0) for x, y in cor]
    (out / "geofence_site.plan").write_text(json.dumps(plan_file([geo["house_area"], geo["forest_area"], cor_geo], (lat0, lon0)), indent=1),
                                            encoding="utf-8")
    f = site["figures"]
    for k in ("house_area", "forest_area"):
        g = f[k]
        print(f"{k}: {g['corners']} corners ({site['corners_in_kml'][k]} points in the KML ring), {g['perimeter_m']:.1f} m around, "
              f"{g['area_m2']:.0f} m2, extent {g['extent_east_north_m'][0]:.1f} m east-west x {g['extent_east_north_m'][1]:.1f} m north-south "
              f"(smallest rectangle {g['smallest_rectangle_m'][0]:.1f} x {g['smallest_rectangle_m'][1]:.1f} m), narrowest {g['narrowest_m']:.1f} m, "
              f"sides {', '.join(f'{s:.1f}' for s in g['sides_m'])} m")
    b = f["between"]
    print(f"nearest edges {b['nearest_edges_m']:.2f} m, centroids {b['centroids_m']:.1f} m apart (corner means "
          f"{b['corner_means_m']:.1f} m), farthest forest corner {b['farthest_forest_corner_from_house_centroid_m']:.1f} m from the "
          f"house centroid ({b['farthest_forest_corner_from_house_corner_mean_m']:.1f} m from its corner mean), forest bearing "
          f"{b['forest_bearing_from_house_deg']:.0f} deg, overlap {b['overlap']}")
    L = f["launch"]
    print(f"launch point: {site['launch']['method']}; {L['to_house_edge_m']:.1f} m from the house area's edge, "
          f"{L['to_house_block_m']:.1f} m from the placeholder house block, {L['to_forest_edge_m']:.1f} m from the forest area")
    r = f["house_patrol"]
    print(f"house patrol route: {r['corners']} corners, {r['length_m']:.1f} m a lap, set in {route['setin_m']} m "
          f"(least distance to the edge {r['least_distance_to_house_area_edge_m']:.2f} m, to the house block "
          f"{r['least_distance_to_house_block_m']:.2f} m), all inside: {r['all_inside_house_area']}")
    print(f"house block: PLACEHOLDER {HOUSE_PLACEHOLDER['length_m']} x {HOUSE_PLACEHOLDER['width_m']} m, roof "
          f"{HOUSE_PLACEHOLDER['roof_m']} m (not measured)")
    print(f"wrote site.json, route_house.json, geofence_house.plan and geofence_site.plan in {out.relative_to(REPO)}")
    if a.check:
        for name, local, g in check(site):
            print(f"check {name}: local {local:.3f} m, from latitude and longitude {g:.3f} m, difference {abs(local - g):.3f} m")


if __name__ == "__main__":
    main()
