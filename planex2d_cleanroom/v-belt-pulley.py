# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "V-belt pulley" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Single-groove V-belt pulley with a hub and a keyed bore.

Frame: axis along +X from the hub end face (x = 0); the keyway is on +Y.
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Polyline, make_face, revolve, Axis, Plane, Box,
                       Pos, Align, export_step)

LENGTH = 40.0
HUB_D = 40.0
HUB_L = 20.0
RIM_D = 80.0
GROOVE_TOP_W = 12.0      # at the outside diameter
GROOVE_ANGLE = 38.0      # included
GROOVE_DEPTH = 11.0
GROOVE_FROM_END = 10.0   # groove centre from the rim end face
BORE_D = 20.0
KEY_W = 6.0
KEY_DEPTH_OVER = 22.8    # bore bottom to keyway floor


def build():
    ro, rh, rb = RIM_D / 2, HUB_D / 2, BORE_D / 2
    gc = LENGTH - GROOVE_FROM_END
    half_top = GROOVE_TOP_W / 2
    half_bot = half_top - GROOVE_DEPTH * math.tan(math.radians(GROOVE_ANGLE / 2))
    pts = [(0, rb), (0, rh), (HUB_L, rh), (HUB_L, ro), (gc - half_top, ro),
           (gc - half_bot, ro - GROOVE_DEPTH), (gc + half_bot, ro - GROOVE_DEPTH),
           (gc + half_top, ro), (LENGTH, ro), (LENGTH, rb)]
    with BuildSketch(Plane.XY) as sk:
        with BuildLine():
            Polyline(*pts, close=True)
        make_face()
    part = revolve(sk.sketch, axis=Axis.X)
    key_top = KEY_DEPTH_OVER - rb
    # keyway: from the axis up to the floor at +key_top, KEY_W wide, through
    part -= Pos(-1, 0, 0) * Box(LENGTH + 2, key_top, KEY_W, align=(Align.MIN, Align.MIN, Align.CENTER))
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
