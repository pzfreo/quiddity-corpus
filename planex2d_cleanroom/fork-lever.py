# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Fork lever" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Fork lever: hub, tapered arm with straight tangent sides, forked end.

Frame: hub axis on Z through the origin, arm along +X, z = 0 the middle plane.
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Line, ThreePointArc, make_face, extrude, Cylinder,
                       Box, Pos, Align, export_step)

CENTRES = 100.0
HUB_R = 22.0            # Ø44
HUB_T = 32.0
BORE_D = 20.0
END_R = 16.0
END_HOLE_D = 10.0
ARM_T = 24.0
SLOT_W = 12.0
SLOT_START_R = 45.0     # slot bottom: R45 about the hub axis


def build():
    # outer tangent lines between the hub circle and the end circle (symmetric about X)
    s = (HUB_R - END_R) / CENTRES
    c = math.sqrt(1 - s * s)
    # unit normal of the upper tangent: (s, c)
    p1 = (HUB_R * s, HUB_R * c)
    p2 = (CENTRES + END_R * s, END_R * c)
    with BuildSketch() as sk:
        with BuildLine():
            Line(p1, p2)
            ThreePointArc(p2, (CENTRES + END_R, 0), (p2[0], -p2[1]))
            Line((p2[0], -p2[1]), (p1[0], -p1[1]))
            ThreePointArc((p1[0], -p1[1]), (-HUB_R, 0), p1)
        make_face()
    part = extrude(sk.sketch, amount=ARM_T / 2, both=True) + Cylinder(HUB_R, HUB_T)
    slot = Box(CENTRES + END_R + 10, 2 * END_R + 2 * HUB_R, SLOT_W, align=(Align.MIN, Align.CENTER, Align.CENTER))
    part -= slot - Cylinder(SLOT_START_R, SLOT_W + 2)
    part -= Cylinder(BORE_D / 2, HUB_T + 2)
    part -= Pos(CENTRES, 0, 0) * Cylinder(END_HOLE_D / 2, ARM_T + 2)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
