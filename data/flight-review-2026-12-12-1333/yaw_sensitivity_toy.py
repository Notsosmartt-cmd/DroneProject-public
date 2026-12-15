"""Static yaw-torque thought experiment, not PX4 SITL or measured aircraft data.

All force and geometry figures are illustrative. Body axes are forward/right/down.
We assume a linear command-to-thrust relationship and a representative 0.1 m
half-width and 0.015 m reaction-torque/thrust ratio; neither is measured.
"""
import json, math
from pathlib import Path

pos = [(0.1, 0.1), (-0.1, -0.1), (0.1, -0.1), (-0.1, 0.1)]
reaction_sign = [1, 1, -1, -1]
ratio = 0.015

def yaw(command, efficiency, forward_deg):
    thrust = [command[i] * efficiency[i] for i in range(4)]
    aero = sum(reaction_sign[i] * ratio * thrust[i] for i in range(4))
    lever = sum(-pos[i][1] * thrust[i] * math.sin(math.radians(forward_deg[i])) for i in range(4))
    return {'reaction': aero, 'tilt_lever': lever, 'total': aero + lever}

cases = {
 'equal_upright': yaw([0.5]*4,[1]*4,[0]*4),
 'equal_all_forward_5deg': yaw([0.5]*4,[1]*4,[5]*4),
 'equal_one_forward_5deg': yaw([0.5]*4,[1]*4,[5,0,0,0]),
 'motor2_half_thrust': yaw([0.5]*4,[1,0.5,1,1],[0]*4),
 'logged_medians_idealized': yaw([0.5811,1,0.1598,0],[1]*4,[0]*4),
 'logged_medians_all_forward_5deg': yaw([0.5811,1,0.1598,0],[1]*4,[5]*4),
}
output={'model':'static illustrative calculation; no time integration, contact dynamics, inertia, PX4 controller, measured thrust, or ESC model', 'case_values_arbitrary_normalized':cases}
Path(__file__).with_name('yaw-sensitivity-toy-2026-12-13.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(output,indent=2))
