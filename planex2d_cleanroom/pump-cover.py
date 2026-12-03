# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Gear pump cover" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Gear pump cover: figure-eight flange with a raised figure-eight boss,
two shaft bores and ten counterbored bolt holes.

Frame: z = 0 on the flat bottom face; the two gear centres lie on the X axis
at x = -17 (blind bore) and x = +17 (through bore with counterbore).
"""
import math
from pathlib import Path
from build123d import Cylinder, Pos, Align, export_step

CENTRES = 34.0           # distance between the gear centres
FLANGE_R = 35.25
FLANGE_T = 12.0
BOSS_R = 18.0
BOSS_H = 8.0             # boss top above the flange top
BOLT_PATH_R = 27.25      # figure-eight bolt path, R27.25 about each centre
BOLTS = 10               # 10x Ø6.6 EQS along the bolt path
BOLT_D = 6.6
BOLT_CB_D = 11.0
BOLT_CB_DEPTH = 6.5      # from the flange top
BLIND_D = 15.0           # left centre, from the bottom face
BLIND_DEPTH = 10.0
THRU_D = 15.0            # right centre
THRU_CB_D = 24.0
THRU_CB_DEPTH = 5.0      # from the boss top


def bolt_positions():
    """Ten holes equally spaced along the figure-eight path (five per lobe)."""
    c = CENTRES / 2
    cusp = math.degrees(math.acos(c / BOLT_PATH_R))   # angle of the path's cusp from the X axis
    lobe_span = 360.0 - 2 * cusp
    per_lobe = BOLTS // 2
    step = lobe_span / per_lobe
    pts = []
    for sx in (-1, 1):
        for k in range(per_lobe):
            a = math.radians(180.0 + (k - (per_lobe - 1) / 2) * step)
            x = BOLT_PATH_R * math.cos(a)
            y = BOLT_PATH_R * math.sin(a)
            pts.append((sx * (-c + x), y))
    return pts


def build():
    c = CENTRES / 2
    top = FLANGE_T + BOSS_H
    a = dict(align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = (Pos(-c, 0) * Cylinder(FLANGE_R, FLANGE_T, **a)) + (Pos(c, 0) * Cylinder(FLANGE_R, FLANGE_T, **a))
    part += Pos(-c, 0, FLANGE_T) * Cylinder(BOSS_R, BOSS_H, **a)
    part += Pos(c, 0, FLANGE_T) * Cylinder(BOSS_R, BOSS_H, **a)
    for x, y in bolt_positions():
        part -= Pos(x, y, -1) * Cylinder(BOLT_D / 2, FLANGE_T + 2, **a)
        part -= Pos(x, y, FLANGE_T - BOLT_CB_DEPTH) * Cylinder(BOLT_CB_D / 2, BOLT_CB_DEPTH + 1, **a)
    part -= Pos(-c, 0, -1) * Cylinder(BLIND_D / 2, BLIND_DEPTH + 1, **a)
    part -= Pos(c, 0, -1) * Cylinder(THRU_D / 2, top + 2, **a)
    part -= Pos(c, 0, top - THRU_CB_DEPTH) * Cylinder(THRU_CB_D / 2, THRU_CB_DEPTH + 1, **a)
    return part


if __name__ == "__main__":
    for p in bolt_positions():
        print(f"bolt ({p[0]:8.3f}, {p[1]:8.3f})")
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
