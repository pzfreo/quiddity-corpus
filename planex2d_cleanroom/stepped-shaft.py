# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Stepped shaft" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Stepped shaft with collar, keyway and retaining-ring groove.

Frame: shaft axis along +X from the left end face (x = 0); the keyway is on +Y.
"""
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Polyline, make_face, revolve, Axis, Plane,
                       SlotOverall, extrude, Pos, export_step)

LENGTH = 120.0
CHAMFER = 1.0            # 2 x 1 x 45 deg, both ends
# (diameter, start, end) from the left end
D_LEFT, L_LEFT = 20.0, 25.0
D_COLLAR, L_COLLAR = 30.0, 10.0
D_MID, L_MID = 25.0, 60.0
D_RIGHT = 20.0
GROOVE_D, GROOVE_W = 19.0, 1.3
GROOVE_FROM_END = 8.7    # right end to the groove's right-hand face
# keyway in the 25 section
KEY_W, KEY_L = 8.0, 40.0
KEY_FROM_COLLAR = 10.0
KEY_BOTTOM_FROM_BASE = 21.0   # keyway floor measured from the opposite side of the 25 diameter


def build():
    x1 = L_LEFT
    x2 = x1 + L_COLLAR
    x3 = x2 + L_MID
    g2 = LENGTH - GROOVE_FROM_END
    g1 = g2 - GROOVE_W
    c = CHAMFER
    r0, rc, rm, rr, rg = D_LEFT / 2, D_COLLAR / 2, D_MID / 2, D_RIGHT / 2, GROOVE_D / 2
    pts = [(0, 0), (0, r0 - c), (c, r0), (x1, r0), (x1, rc), (x2, rc), (x2, rm), (x3, rm), (x3, rr),
           (g1, rr), (g1, rg), (g2, rg), (g2, rr), (LENGTH - c, rr), (LENGTH, rr - c), (LENGTH, 0)]
    with BuildSketch(Plane.XY) as sk:
        with BuildLine():
            Polyline(*pts, close=True)
        make_face()
    shaft = revolve(sk.sketch, axis=Axis.X)
    # keyway: slot in plan (XZ), cut down from the top to the floor height
    floor_y = KEY_BOTTOM_FROM_BASE - rm
    kx = x2 + KEY_FROM_COLLAR + KEY_L / 2
    slot = Plane.XZ.offset(-floor_y) * SlotOverall(KEY_L, KEY_W)  # Plane.XZ normal is -Y, so this sits at +floor_y
    key = Pos(kx, 0, 0) * extrude(slot, amount=20, dir=(0, 1, 0))
    return shaft - key


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
