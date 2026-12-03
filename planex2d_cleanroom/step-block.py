# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Step block" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Step block: low step with two holes, high block with a vertical slot and a
horizontal cross hole.

Frame: x from the left (low-step) end, y back from the front face, z up from
the bottom face.
"""
from pathlib import Path
from build123d import Box, Cylinder, SlotCenterToCenter, extrude, Pos, Rot, Align, export_step

LENGTH = 80.0
DEPTH = 50.0
HEIGHT = 40.0
STEP_LEN = 35.0
STEP_H = 20.0
HOLE_D = 9.0             # 2x, vertical, through the step
HOLE_X = 12.0
HOLE_EDGE = 12.0         # from the front and back faces
SLOT_W = 10.0
SLOT_X = STEP_LEN + 15.0  # slot centre line from the left end
SLOT_Y0, SLOT_Y1 = 10.0, 35.0  # slot end-centres from the front face
CROSS_D = 8.0            # horizontal hole along X through the high block
CROSS_FROM_TOP = 10.0
CROSS_Y = DEPTH / 2      # 25 from the front, as dimensioned in the left view


def build():
    mn = (Align.MIN, Align.MIN, Align.MIN)
    part = Box(LENGTH, DEPTH, HEIGHT, align=mn)
    part -= Pos(-1, -1, STEP_H) * Box(STEP_LEN + 1, DEPTH + 2, HEIGHT, align=mn)
    for y in (HOLE_EDGE, DEPTH - HOLE_EDGE):
        part -= Pos(HOLE_X, y, -1) * Cylinder(HOLE_D / 2, STEP_H + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    slot = SlotCenterToCenter(SLOT_Y1 - SLOT_Y0, SLOT_W, rotation=90)
    part -= Pos(SLOT_X, (SLOT_Y0 + SLOT_Y1) / 2, -1) * extrude(slot, HEIGHT + 2)
    part -= Pos(STEP_LEN - 1, CROSS_Y, HEIGHT - CROSS_FROM_TOP) * Rot(0, 90, 0) * Cylinder(
        CROSS_D / 2, LENGTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
