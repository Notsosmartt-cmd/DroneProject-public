"""Body states the motion library does not hold: crouched, bending over, sitting on the ground, kneeling.

The motion-capture library (out/mocap_poses.json) holds walking, turning and standing only. Each pose here is built in the
library's own form (joint positions, hips at the origin, body facing -Y, Z up), with the segment lengths of a standing
library pose, so `people.Person.mocap` poses the body from it the same way. Angles are drawn from ranges; nothing here is
fitted to footage.

    from poses import STATES, make
    p = make("crouch", rng, stand_pose, joints)      # list of [x, y, z] in the library's joint order
    person.mocap(p, joints)
"""
import math

STATES = ("crouch", "bend", "sit", "kneel")


def _sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def _add(a, b):
    return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]


def _scale(a, s):
    return [a[0] * s, a[1] * s, a[2] * s]


def _len(a):
    return math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2)


def _pitch(deg, side=0.0):
    """Unit direction tilted deg degrees from straight down towards the front (-Y); side tilts it out along X."""
    a = math.radians(deg)
    d = [side, -math.sin(a), -math.cos(a)]
    n = _len(d)
    return [d[0] / n, d[1] / n, d[2] / n]


def _up(deg, side=0.0):
    """Unit direction tilted deg degrees from straight up towards the front (-Y)."""
    a = math.radians(deg)
    d = [side, -math.sin(a), math.cos(a)]
    n = _len(d)
    return [d[0] / n, d[1] / n, d[2] / n]


def make(state, rng, stand, joints):
    """A pose for state, from the segment lengths of one standing library pose (its "p" list)."""
    P = {n: list(x) for n, x in zip(joints, stand)}
    seg = lambda a, b: _len(_sub(P[b], P[a]))
    L = {
        "hips_spine": seg("Hips", "Spine"), "spine_chest": seg("Spine", "Chest"), "chest_neck": seg("Chest", "Neck"),
        "neck_head": seg("Neck", "Head"), "thigh": (seg("UpperLeg_L", "LowerLeg_L") + seg("UpperLeg_R", "LowerLeg_R")) / 2,
        "shin": (seg("LowerLeg_L", "Foot_L") + seg("LowerLeg_R", "Foot_R")) / 2,
        "foot": (seg("Foot_L", "Toes_L") + seg("Foot_R", "Toes_R")) / 2,
        "upper": (seg("UpperArm_L", "LowerArm_L") + seg("UpperArm_R", "LowerArm_R")) / 2,
        "fore": (seg("LowerArm_L", "Hand_L") + seg("LowerArm_R", "Hand_R")) / 2,
    }
    u = lambda lo, hi: rng.uniform(lo, hi)
    # angles (degrees), all in the body's frame before it is turned to face its heading (not relative to the parent
    # segment): thigh, shin and arm from straight down, forward positive; torso from straight up, forward positive
    if state == "crouch":
        thigh = {"L": u(95, 125), "R": u(95, 125)}
        shin = {s: -u(15, 35) for s in "LR"}                  # knees ahead of the ankles
        torso, head = u(25, 50), u(-10, 15)
        arm = {s: (u(35, 75), u(40, 90)) for s in "LR"}       # upper arm forward, elbow bend
        spread = u(0.08, 0.22)
    elif state == "bend":
        thigh = {s: u(-5, 15) for s in "LR"}
        shin = {s: thigh[s] - u(5, 25) for s in "LR"}
        torso, head = u(60, 95), u(-40, -10)
        arm = {s: (u(-10, 25), u(0, 30)) for s in "LR"}       # arms hang towards the ground (angles are from straight down)
        spread = u(0.0, 0.1)
    elif state == "sit":
        thigh = {s: u(100, 135) for s in "LR"}                # knees up
        shin = {s: u(5, 40) for s in "LR"}                    # feet out in front
        torso, head = u(-25, 10), u(-5, 20)
        back = rng.random() < 0.5                             # hands behind on the ground, or on the knees
        arm = {s: ((-u(25, 45), u(0, 15)) if back else (u(40, 70), u(30, 70))) for s in "LR"}
        spread = u(0.05, 0.25)
    elif state == "kneel":
        down, up_ = ("L", "R") if rng.random() < 0.5 else ("R", "L")
        thigh = {down: u(-10, 10), up_: u(80, 100)}
        shin = {down: -u(80, 100), up_: u(-10, 10)}           # the down knee's shin lies back along the ground
        torso, head = u(-5, 20), u(-5, 15)
        arm = {s: (u(10, 50), u(10, 60)) for s in "LR"}
        spread = u(0.02, 0.12)
    else:
        raise ValueError(state)

    out = {n: list(x) for n, x in P.items()}
    hips = [0.0, 0.0, 0.0]
    out["Hips"] = hips
    # spine: lean forward by torso degrees, the head by torso + head
    out["Spine"] = _add(hips, _scale(_up(torso * 0.6), L["hips_spine"]))
    out["Chest"] = _add(out["Spine"], _scale(_up(torso), L["spine_chest"]))
    out["Neck"] = _add(out["Chest"], _scale(_up(torso), L["chest_neck"]))
    out["Head"] = _add(out["Neck"], _scale(_up(torso + head), L["neck_head"]))
    # shoulders and arms: shoulder points move with the chest (same offsets from the neck, turned by the lean)
    lean = math.radians(torso)
    for s in "LR":
        for name in (f"Shoulder_{s}", f"UpperArm_{s}"):
            off = _sub(P[name], P["Neck"])
            # turn the offset about X by the lean (forward is -Y)
            y = off[1] * math.cos(lean) - off[2] * math.sin(lean)
            z = off[1] * math.sin(lean) + off[2] * math.cos(lean)
            out[name] = _add(out["Neck"], [off[0], y, z])
        side = 0.15 if s == "L" else -0.15
        a_up, elbow = arm[s]
        upper_dir = _pitch(a_up, side)
        fore_dir = _pitch(a_up + elbow, side * 0.5)
        out[f"LowerArm_{s}"] = _add(out[f"UpperArm_{s}"], _scale(upper_dir, L["upper"]))
        out[f"Hand_{s}"] = _add(out[f"LowerArm_{s}"], _scale(fore_dir, L["fore"]))
    # legs: hip joints stay where the library put them, knees spread apart by `spread` (sideways share)
    for s in "LR":
        side = spread if s == "L" else -spread
        knee_dir = _pitch(thigh[s], side)
        shin_dir = _pitch(shin[s], side * 0.3)
        out[f"LowerLeg_{s}"] = _add(out[f"UpperLeg_{s}"], _scale(knee_dir, L["thigh"]))
        out[f"Foot_{s}"] = _add(out[f"LowerLeg_{s}"], _scale(shin_dir, L["shin"]))
        toe = [0.0, -1.0, -0.15] if state != "kneel" or shin[s] > -45 else [0.0, 0.3, -1.0]   # the down foot's toes on the ground
        n = _len(toe)
        out[f"Toes_{s}"] = _add(out[f"Foot_{s}"], _scale([t / n for t in toe], L["foot"]))
    return [out[n] for n in joints]
