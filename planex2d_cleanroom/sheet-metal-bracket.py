# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Sheet-metal bracket" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Sheet-metal bracket: 2 mm sheet bent 90 degrees with an inside radius of 2,
one Ø6.6 hole in each flange.

Frame: x from the outside face of the upright flange, y up from the underside
of the base flange, z across the 25 width (z = 0 the middle plane).
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Line, ThreePointArc, make_face, extrude, Cylinder,
                       Pos, Rot, export_step)

T = 2.0
R_IN = 2.0
K = 0.4
WIDTH = 25.0
BASE_LEN = 40.0         # outside, along X
UP_H = 30.0             # outside, along Y
HOLE_D = 6.6
BASE_HOLE_X = 25.0      # from the upright's outside face
UP_HOLE_Y = 18.0        # from the base's underside


def flat_length():
    ba = math.pi / 2 * (R_IN + K * T)
    return (BASE_LEN - R_IN - T) + (UP_H - R_IN - T) + ba, ba


def build():
    ro = R_IN + T
    c = (ro, ro)  # bend centre
    s = math.sqrt(0.5)
    with BuildSketch() as sk:
        with BuildLine():
            Line((ro, 0), (BASE_LEN, 0))
            Line((BASE_LEN, 0), (BASE_LEN, T))
            Line((BASE_LEN, T), (ro, T))
            ThreePointArc((ro, T), (c[0] - R_IN * s, c[1] - R_IN * s), (T, ro))
            Line((T, ro), (T, UP_H))
            Line((T, UP_H), (0, UP_H))
            Line((0, UP_H), (0, ro))
            ThreePointArc((0, ro), (c[0] - ro * s, c[1] - ro * s), (ro, 0))
        make_face()
    part = extrude(sk.sketch, amount=WIDTH / 2, both=True)
    part -= Pos(BASE_HOLE_X, T / 2, 0) * Rot(90, 0, 0) * Cylinder(HOLE_D / 2, 3 * T)
    part -= Pos(T / 2, UP_HOLE_Y, 0) * Rot(0, 90, 0) * Cylinder(HOLE_D / 2, 3 * T)
    return part


if __name__ == "__main__":
    L, ba = flat_length()
    print(f"flat length {L:.4f}, bend allowance {ba:.4f}")
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
