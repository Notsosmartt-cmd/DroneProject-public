"""People's motion and the drone camera for the simulated video tests (docs/VIDEO_TEST_PLAN.md, steps 1 and 3).

No Blender here: this turns a scenario (step 2, scenarios/videotest_v1/*.json) into per-frame numbers, which env_video.py
applies to people.Person and the camera. Coordinates are the scenario's own frame in metres: the drone starts on the -Y
side looking toward +Y, so walking toward +Y is walking away from it. Headings follow people.py: degrees, 0 faces -Y
(toward the drone's start), counter-clockwise positive; "camera" = 0, "away" = 180.

Walker: plays motion_clips.py clips. Walking moves the person along the path by the distance the clip walks (its
"progress" track), scaled by the person's leg length over the actor's ("leg_m"), so feet do not slide on straight stretches; the clip loops at its matched loop point for any length.
Standing plays standing and gesture clips one after another. Changes between clips blend over BLEND_S. Turning is limited
to TURN_DEG_S degrees a second. People yield to each other: a step that would bring someone within YIELD_M of another
person, and closer to them, waits until the way clears (plan_clip moves everyone together frame by frame).

DroneCamera: follow (keeps its bearing and distance from the target with a lag, speed and acceleration limits),
hover (holds its first position, turns to keep the target in view, or with aim "fixed" holds its first aim too) or orbit (circles the target's starting point);
a small smooth wobble on position and aim; the aim follows the target's chest with a short lag.
"""
import json
import math
from pathlib import Path

import numpy as np

BLEND_S = 0.4
TURN_DEG_S = 150.0
YIELD_M = 0.75
CHEST_M = 1.2
DETOUR_DEG = (35, -35, 70, -70)
WAIT_FRAMES = 3                 # frames blocked before a walker switches to a standing clip


def heading_of(v):
    return math.degrees(math.atan2(v[0], -v[1]))


def face_heading(face, current=0.0):
    if face is None:
        return current
    if face == "camera":
        return 0.0
    if face == "away":
        return 180.0
    return float(face)


def turn_toward(h, goal, max_step):
    d = (goal - h + 180) % 360 - 180
    return (h + max(-max_step, min(max_step, d)) + 180) % 360 - 180


class Clips:
    def __init__(self, path):
        data = json.loads(Path(path).read_text())
        self.fps, self.joints = data["fps"], data["joints"]
        self.walk, self.stand = data["walk"], data["stand"]
        for c in self.walk + self.stand:
            c["frames"] = np.array(c["frames"])
            if "progress" in c:
                c["progress"] = np.array(c["progress"])


class Walker:
    """One person's per-frame pose (joint points, facing -Y), ground position and heading for a whole clip."""

    def __init__(self, spec, clips, rng, fps, seconds):
        self.clips, self.rng, self.fps = clips, rng, fps
        self.step = clips.fps / fps                               # clip frames per video frame
        self.xy = np.array(spec["start"], float)
        self.heading = face_heading(spec.get("face", "camera"))
        self.plan = list(spec.get("plan", []))
        self.style = spec.get("style")                             # optional: only clips of this style
        self.leg_m = spec.get("leg_m")                             # the person's hip-to-ankle length: strides scale to it
        self.frames = []
        self.source, self.k, self.distance = None, 0.0, 0.0
        self.blend_from, self.blend_left = None, 0
        self.segment, self.segment_time = None, 0.0
        self.blocked = None                                        # set by plan_clip: may this step be taken?
        self.waiting = 0                                           # frames spent waiting for the way to clear

    # ----- clip choice and playback -----
    def _pick(self, kind):
        pool = self.clips.walk if kind == "walk" else self.clips.stand
        if self.style:
            pool = [c for c in pool if c["name"].split("_")[2] == self.style] or pool
        return pool[self.rng.integers(len(pool))]

    def _start(self, kind):
        old = self._pose() if self.source is not None else None
        self.source, self.kind, self.k = self._pick(kind), kind, 0.0
        if kind == "walk":
            self.k = float(self.rng.integers(len(self.source["frames"]) // 2))    # start anywhere in the step cycle
        if old is not None:
            self.blend_from, self.blend_left = old, int(round(BLEND_S * self.fps))

    def _pose(self):
        f = self.source["frames"]
        k = min(self.k, len(f) - 1)
        i = int(k)
        j = min(i + 1, len(f) - 1)
        t = k - i
        return f[i] * (1 - t) + f[j] * t

    def _advance(self):
        """Move the clip on by one video frame; returns forward metres walked (walk clips)."""
        c = self.source
        last = len(c["frames"]) - 1
        if self.kind == "stand":
            self.k += self.step
            if self.k > last:
                self._start("stand")
            return 0.0
        prog = c["progress"]
        k0, k1 = self.k, self.k + self.step
        scale = 1.0
        if self.leg_m:
            if "leg_m" not in c:
                J = {n: i for i, n in enumerate(self.clips.joints)}
                c["leg_m"] = float(np.linalg.norm(c["frames"][:, J["UpperLeg_L"]] - c["frames"][:, J["Foot_L"]], axis=1).mean())
            scale = self.leg_m / c["leg_m"]
        moved = 0.0
        if k1 <= last:
            moved = np.interp(k1, np.arange(len(prog)), prog) - np.interp(k0, np.arange(len(prog)), prog)
        else:
            moved = prog[last] - np.interp(k0, np.arange(len(prog)), prog)
            moved += c["loop_gain"] - (prog[last] - prog[c["loop"]])            # the step across the loop seam
            k1 = c["loop"] + (k1 - last - 1)
            moved += np.interp(k1, np.arange(len(prog)), prog) - prog[c["loop"]]
        self.k = k1
        return float(moved) * scale

    # ----- the plan -----
    def _next(self):
        if self.segment is None:
            self.segment = self.plan.pop(0) if self.plan else {"stand": 1e9}
            self.segment_time = 0.0
            self._start("walk" if "walk_to" in self.segment else "stand")
        seg = self.segment
        moved = self._advance()
        max_turn = TURN_DEG_S / self.fps
        if "walk_to" in seg:
            goal = np.array(seg["walk_to"], float)
            to_goal = goal - self.xy
            dist = float(np.linalg.norm(to_goal))
            want = heading_of(to_goal) if dist > 1e-6 else self.heading
            self.heading = turn_toward(self.heading, want, max_turn)
            h = math.radians(self.heading)
            stride = moved if self.kind == "walk" else 0.0            # standing while waiting: test the way with a probe step
            probe = max(stride, 0.06)
            new = goal.copy() if stride >= dist else self.xy + probe * np.array([math.sin(h), -math.cos(h)])
            free = not (self.blocked and self.blocked(self, new))
            side = None
            if not free:
                # step around: the same stride at 35 or 70 degrees to either side, if that way is clear and still gets
                # nearer the goal (two people meeting head-on both turn the same way and pass)
                for off in DETOUR_DEG:
                    d = math.radians(self.heading + off)
                    cand = self.xy + probe * np.array([math.sin(d), -math.cos(d)])
                    if not self.blocked(self, cand) and np.linalg.norm(goal - cand) < dist:
                        side = (cand, off)
                        break
            if free or side:
                self.waiting = 0
                if self.kind == "walk":                            # move only on a walking clip
                    if free and stride >= dist:
                        self.xy = goal.copy()
                        self.segment = None
                    elif free:
                        self.xy = self.xy + stride * np.array([math.sin(h), -math.cos(h)])
                    else:
                        self.xy = self.xy + stride * (side[0] - self.xy) / probe
                        self.heading = turn_toward(self.heading, self.heading + side[1], max_turn)
                else:
                    self._start("walk")                            # the way is clear again: walk on
            else:
                self.waiting += 1                                  # yield: wait for the way to clear
                if self.waiting >= WAIT_FRAMES and self.kind == "walk":
                    self._start("stand")                           # a walking clip played on the spot slides the feet
        else:
            goal = face_heading(seg.get("face"), self.heading)
            self.heading = turn_toward(self.heading, goal, max_turn)
            self.segment_time += 1 / self.fps
            if self.segment_time >= seg["stand"]:
                self.segment = None
        pose = self._pose()
        if self.blend_left:
            w = 1 - self.blend_left / (BLEND_S * self.fps + 1)
            pose = self.blend_from * (1 - w) + pose * w
            self.blend_left -= 1
        h = math.radians(self.heading)
        rot = np.array([[math.cos(h), -math.sin(h)], [math.sin(h), math.cos(h)]])
        sway = rot @ pose[0, :2]                                   # the hips' side sway, turned with the body
        return {"points": pose.round(4).tolist(), "xy": (self.xy + sway).round(4).tolist(), "heading": round(self.heading, 2),
                "kind": self.kind, "clip": self.source["name"]}


class DroneCamera:
    """Per-frame drone position and aim point in the scenario frame (z up, metres above the target's ground)."""

    def __init__(self, spec, target_xy, fps, rng):
        self.fps = fps
        mode = spec.get("mode", "follow")
        dist, height = spec.get("distance_m", 9.0), spec.get("height_m", 6.0)
        bearing = math.radians(spec.get("bearing_deg", 0.0))      # 0: drone on the -Y side of the target
        lag, vmax, amax = spec.get("lag_s", 0.8), spec.get("max_speed", 3.0), spec.get("max_acc", 2.0)
        wobble = spec.get("wobble_m", 0.05)
        omega = math.radians(spec.get("orbit_deg_s", 12.0))
        target = np.array(target_xy, float)
        n = len(target)
        offset = lambda b: dist * np.array([math.sin(b), -math.cos(b)])
        start = np.r_[target[0] + offset(bearing), height]
        centre = target[0].copy()
        pos, vel = start.copy(), np.zeros(3)
        aim = np.r_[target[0], CHEST_M]
        phases = rng.uniform(0, 2 * math.pi, 6)
        self.eye, self.look = [], []
        dt = 1 / fps
        for f in range(n):
            if mode == "orbit":
                b = bearing + omega * f * dt
                want = np.r_[centre + offset(b), height]
            elif mode == "hover":
                want = start
            else:
                want = np.r_[target[f] + offset(bearing), height]
            # critically damped chase with speed and acceleration limits
            k = 1.0 / max(lag, 1e-3)
            acc = k * k * (want - pos) - 2 * k * vel
            a = np.linalg.norm(acc[:2])
            if a > amax:
                acc[:2] *= amax / a
            vel = vel + acc * dt
            v = np.linalg.norm(vel[:2])
            if v > vmax:
                vel[:2] *= vmax / v
            pos = pos + vel * dt
            t = f * dt
            shake = wobble * np.array([math.sin(1.3 * t + phases[0]), math.sin(0.9 * t + phases[1]), 0.5 * math.sin(1.7 * t + phases[2])])
            if spec.get("aim", "track") == "track":           # "fixed": the gimbal holds its first aim (the target can leave the frame)
                aim = aim + (np.r_[target[f], CHEST_M] - aim) * min(1.0, dt / 0.2)
            aim_shake = wobble * np.array([math.sin(1.1 * t + phases[3]), math.sin(1.5 * t + phases[4]), math.sin(0.7 * t + phases[5])])
            self.eye.append((pos + shake).round(4).tolist())
            self.look.append((aim + aim_shake).round(4).tolist())
        e = np.array(self.eye)
        v = np.linalg.norm(np.diff(e[:, :2], axis=0), axis=1) * fps
        acc = np.abs(np.diff(v)) * fps
        self.max_speed = float(v.max()) if len(v) else 0.0
        self.max_acc = float(np.percentile(acc, 99)) if len(acc) else 0.0


def plan_clip(scenario, clips, seed=None):
    """All people's frames and the camera path for one scenario."""
    rng = np.random.default_rng(scenario.get("seed", 0) if seed is None else seed)
    fps, seconds = scenario["fps"], scenario["seconds"]
    people = {p["id"]: Walker(p, clips, rng, fps, seconds) for p in scenario["people"]}

    def blocked(me, new):
        """Pedestrians yield: no step that brings a person within YIELD_M of another and closer to them."""
        for other in people.values():
            if other is me:
                continue
            d_new = float(np.linalg.norm(new - other.xy))
            if d_new < YIELD_M and d_new < float(np.linalg.norm(me.xy - other.xy)):
                return True
        return False

    for w in people.values():
        w.blocked = blocked
    for _ in range(int(round(seconds * fps))):
        for w in people.values():
            w.frames.append(w._next())
    lead = scenario["camera"].get("watch", next((p["id"] for p in scenario["people"] if p.get("role") == "target"), scenario["people"][0]["id"]))
    cam = DroneCamera(scenario["camera"], [fr["xy"] for fr in people[lead].frames], fps, rng)
    return people, cam
