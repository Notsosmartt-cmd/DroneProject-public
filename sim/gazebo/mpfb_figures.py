"""MPFB people in place of Gazebo's stock actor in the figures worlds (docs/SIM_PLAN.md phase 10, step 7).

make_world.py --layout <scene> --figure-paths standable --people <set> calls mpfb_actors() on the actors it wrote:
each stock figure (actor_blue, actor_green) becomes the MPFB figure the set names (exported by
sim/gazebo/export_shirt_person.py), with two animations, "walking" (interpolate_x, so the legs keep step with the path)
and "standing" (an idle), and its one scripted trajectory is cut into walking and standing trajectories: a stretch
where the figure stays on one spot (standing, turning on the spot) plays the idle instead of a frozen stride. Paths,
timing and actor names are unchanged, so tools/actor_truth.py (which chains the trajectories) gives the same truth.

Sets (world name gets _<set>):
  mpfb            target: the shirt wearer (actor_shirt); crosser: red long-sleeved top (actor_mpfb_red)
  mpfb_lookalike  crosser: the same blue cloth as the shirt without its print (actor_mpfb_lookalike)
  mpfb_blue       crosser: a plain blue short-sleeved top (actor_mpfb_blue)
  mpfb_print      crosser: the same blue cloth with another white print (actor_mpfb_print; problem S14)
"""
import math
import re
from pathlib import Path

MODELS = Path(__file__).resolve().parent / "models"
PEOPLE_SETS = {
    "mpfb": {"actor_blue": "actor_shirt", "actor_green": "actor_mpfb_red"},
    "mpfb_lookalike": {"actor_blue": "actor_shirt", "actor_green": "actor_mpfb_lookalike"},
    "mpfb_blue": {"actor_blue": "actor_shirt", "actor_green": "actor_mpfb_blue"},
    "mpfb_print": {"actor_blue": "actor_shirt", "actor_green": "actor_mpfb_print"},
}
FIGURE_OF = {"actor_shirt": "shirt", "actor_mpfb_red": "red", "actor_mpfb_lookalike": "lookalike", "actor_mpfb_blue": "blue", "actor_mpfb_print": "printlook"}
_WP = re.compile(r"<waypoint><time>([-\d.e]+)</time><pose>([^<]+)</pose></waypoint>")


def _segments(wps):
    """wps: [(t, [x, y, z, r, p, yaw])]. Runs of intervals that move (walking) or stay on the spot (standing)."""
    out = []
    for i in range(len(wps) - 1):
        (_t0, a), (_t1, b) = wps[i], wps[i + 1]
        kind = "walking" if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-4 else "standing"
        if out and out[-1][0] == kind:
            out[-1][1].append(i + 1)
        else:
            out.append((kind, [i, i + 1]))
    return out


def _actor_xml(name, model, block, wps):
    loop = re.search(r"<loop>(\w+)</loop>", block).group(1)
    delay = re.search(r"<delay_start>([-\d.]+)</delay_start>", block).group(1)
    walk, stand = f"model://{model}/meshes/walk.dae", f"model://{model}/meshes/stand.dae"
    trajs = []
    for k, (kind, idx) in enumerate(_segments(wps)):
        t0 = wps[idx[0]][0]
        lines = "\n".join(f"          <waypoint><time>{wps[i][0] - t0:.2f}</time><pose>{' '.join(f'{v:.4f}' if j == 5 else f'{v:.3f}' for j, v in enumerate(wps[i][1]))}</pose></waypoint>"
                          for i in idx)
        trajs.append(f'        <trajectory id="{k}" type="{kind}">\n{lines}\n        </trajectory>')
    return f"""    <actor name="{name}">
      <skin><filename>{walk}</filename><scale>1.0</scale></skin>
      <animation name="walking"><filename>{walk}</filename><interpolate_x>true</interpolate_x></animation>
      <animation name="standing"><filename>{stand}</filename></animation>
      <script>
        <loop>{loop}</loop>
        <delay_start>{delay}</delay_start>
        <auto_start>true</auto_start>
{chr(10).join(trajs)}
      </script>
    </actor>"""


def mpfb_actors(actors, people):
    """The actors XML (as make_world.py writes it) with the stock figures swapped for the set's MPFB figures."""
    swap = PEOPLE_SETS[people]
    missing = [m for m in swap.values() if not (MODELS / m / "meshes" / "walk.dae").exists()
               or not (MODELS / m / "meshes" / "stand.dae").exists()]
    if missing:
        raise SystemExit(f"MPFB figures not exported: {missing}; run sim/gazebo/export_shirt_person.py --figure "
                         f"{' / '.join(FIGURE_OF.get(m, m) for m in missing)} (Blender 5.3, see its header)")

    def one(match):
        block = match.group(0)
        name = re.search(r'<actor name="([^"]+)"', block).group(1)
        model = re.search(r"model://([^/]+)/meshes/walk\.dae", block).group(1)
        if model not in swap:
            return block
        wps = [(float(t), [float(v) for v in pose.split()]) for t, pose in _WP.findall(block)]
        return _actor_xml(name, swap[model], block, wps)

    return re.sub(r"    <actor name=.*?</actor>", one, actors, flags=re.S)


if __name__ == "__main__":
    # Any world with the stock figures (actor_blue, actor_green), e.g. the slow-follow course:
    #   python3 -I sim/gazebo/mpfb_figures.py sim/gazebo/worlds/shirt_follow.sdf mpfb
    # writes <world>_<set>.sdf beside it with the world renamed to match (run_sim.sh --world <world>_<set>); the paths,
    # timing and actor names are unchanged, so truth_bridge.py --world <world>_<set> gives the same truth.
    import sys
    src, people = Path(sys.argv[1]), sys.argv[2]
    text = src.read_text(encoding="utf-8")
    name = re.search(r'<world name="([^"]+)">', text).group(1)
    out = src.with_name(f"{src.stem}_{people}.sdf")
    text = mpfb_actors(text, people).replace(f'<world name="{name}">', f'<world name="{name}_{people}">', 1)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out} (world {name}_{people}): {PEOPLE_SETS[people]}")
