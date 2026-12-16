"""When does the drone hover, for real? (problem S16; the criteria are the second-flight checks' of 2026-12-12)

PX4 reports Hold as soon as it is within its own acceptance distance of the take-off height (0.8 m: at 1.2 m of 2.0), so the
mode alone does not mean hovering. Ready: armed, in Hold, and for 2 s without a break the height within 0.2 m of the one asked
for, climbing or sinking under 0.2 m/s, moving sideways under 0.25 m/s and 0.3 m in all, tilted under 10 degrees, with the
position and attitude messages no older than 0.5 s. Anything out of bounds starts the 2 s again."""
import math


class Ready:
    def __init__(self, height_m, dwell_s=2.0, max_age_s=0.5, tilt_deg=10):
        self.tilt = tilt_deg        # the real drone hovers 10 degrees nose-up (finding 190): 15 for it
        self.h, self.dwell, self.age, self.since, self.at, self.why = height_m, dwell_s, max_age_s, None, None, "no data"

    def update(self, now, mode, armed, pos, att):
        """pos: (time, north, east, height, vn, ve, vz) or None; att: (time, roll, pitch) in radians or None. True when ready."""
        self.why = self.fault(now, mode, armed, pos, att)
        if self.why:
            self.since = None
            return False
        if self.since is None:
            self.since, self.at = now, pos[1:3]
        if math.hypot(pos[1] - self.at[0], pos[2] - self.at[1]) > 0.3:
            self.since, self.why = None, "drifting"
            return False
        return now - self.since >= self.dwell

    def fault(self, now, mode, armed, pos, att):
        if not armed:
            return "not armed"
        if mode != "Hold":
            return "mode " + mode
        if pos is None or att is None or not all(math.isfinite(v) for v in (*pos, *att)):
            return "no position or attitude"
        if now - pos[0] > self.age or now - att[0] > self.age:
            return "stale data"
        if abs(pos[3] - self.h) > 0.2:
            return f"height {pos[3]:.2f} m"
        if abs(pos[6]) > 0.2:
            return "climbing or sinking"
        if math.hypot(pos[4], pos[5]) > 0.25:
            return "moving sideways"
        if max(abs(att[1]), abs(att[2])) > math.radians(self.tilt):
            return "tilted"
        return ""


def _test():
    def feed(f, secs=6.0, mode="Hold", armed=True):
        r, t = Ready(2.0), 0.0
        while t < secs:
            pos, att = f(t)
            if r.update(t, mode, armed, pos, att):
                return round(t, 1)
            t += 0.05
        return None

    still = lambda t: ((t, 0, 0, 2.0, 0, 0, 0), (t, 0, 0))  # noqa: E731
    assert feed(still) == 2.0
    assert feed(still, mode="Takeoff") is None and feed(still, armed=False) is None
    assert feed(lambda t: ((t, 0, 0, min(2.0, 1.2 + 0.25 * t), 0, 0, 0.25 if t < 3.2 else 0), (t, 0, 0))) >= 5.1     # early Hold, still climbing
    assert feed(lambda t: ((t, 0, 0, 1.4, 0, 0, 0), (t, 0, 0))) is None                                            # never gets there
    assert feed(lambda t: (None, (t, 0, 0))) is None and feed(lambda t: ((t, 0, 0, float("nan"), 0, 0, 0), (t, 0, 0))) is None
    assert feed(lambda t: ((min(t, 1.0), 0, 0, 2.0, 0, 0, 0), (t, 0, 0))) is None                                  # the messages stop
    assert feed(lambda t: ((t, 0.2 * t, 0, 2.0, 0.2, 0, 0), (t, 0, 0))) is None                                    # slow drift
    assert feed(lambda t: ((t, 0, 0, 2.0, 0, 0, 0), (t, 0.3, 0))) is None                                          # leaning
    print("ready.py: all cases pass")


if __name__ == "__main__":
    _test()
