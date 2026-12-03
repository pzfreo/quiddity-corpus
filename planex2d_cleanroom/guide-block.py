# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Guide block" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Guide block: block with a through T-slot and two counterbored holes.

Frame: z up from the bottom face, centred in X and Y; the T-slot runs along Y.
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Align, export_step

LENGTH = 100.0
DEPTH = 60.0
HEIGHT = 40.0
SLOT_NECK_W = 14.0
SLOT_NECK_H = 12.0      # from the top down to the wide part
SLOT_HEAD_W = 24.0
SLOT_HEAD_H = 8.0
HOLE_D = 9.0            # 2x through
CB_D = 15.0             # 2x counterbore
CB_DEPTH = 9.0
HOLE_PITCH = 70.0


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    part = Box(LENGTH, DEPTH, HEIGHT, align=c)
    part -= Pos(0, 0, HEIGHT - SLOT_NECK_H) * Box(SLOT_NECK_W, DEPTH + 2, SLOT_NECK_H + 1, align=c)
    part -= Pos(0, 0, HEIGHT - SLOT_NECK_H - SLOT_HEAD_H) * Box(SLOT_HEAD_W, DEPTH + 2, SLOT_HEAD_H, align=c)
    for x in (-HOLE_PITCH / 2, HOLE_PITCH / 2):
        part -= Pos(x, 0, -1) * Cylinder(HOLE_D / 2, HEIGHT + 2, align=c)
        part -= Pos(x, 0, HEIGHT - CB_DEPTH) * Cylinder(CB_D / 2, CB_DEPTH + 1, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
