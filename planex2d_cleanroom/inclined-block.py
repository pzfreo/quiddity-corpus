# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Inclined block" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Inclined block: block with a 30 degree sloped top, two vertical holes and a
counterbored hole square to the slope.

Frame: x from the left (full-height) end, y back from the front face, z up.
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Polyline, make_face, extrude, Plane, Cylinder,
                       Pos, Rot, Align, Location, export_step)

LENGTH = 80.0
WIDTH = 40.0
HEIGHT = 45.0
END_H = 20.0            # height at the right-hand end
SLOPE = 30.0            # degrees from the horizontal
HOLE_D = 9.0            # 2x vertical, through
HOLE_X = 12.0
HOLE_Y = (10.0, 30.0)   # 10 from the front, 20 apart
INC_D = 6.6             # square to the slope, through to the bottom
INC_CB_D = 11.0
INC_CB_DEPTH = 6.5
INC_FROM_LOW_EDGE = 20.0  # along the slope from its lower edge (view A)


def build():
    run = (HEIGHT - END_H) / math.tan(math.radians(SLOPE))
    x_top = LENGTH - run
    with BuildSketch(Plane.XZ) as sk:
        with BuildLine():
            Polyline((0, 0), (LENGTH, 0), (LENGTH, END_H), (x_top, HEIGHT), (0, HEIGHT), close=True)
        make_face()
    part = extrude(sk.sketch, amount=-WIDTH)  # Plane.XZ normal is -Y; negative amount extrudes to +Y
    for y in HOLE_Y:
        part -= Pos(HOLE_X, y, -1) * Cylinder(HOLE_D / 2, HEIGHT + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    a = math.radians(SLOPE)
    cx = LENGTH - INC_FROM_LOW_EDGE * math.cos(a)
    cz = END_H + INC_FROM_LOW_EDGE * math.sin(a)
    # hole axis is the slope normal, (sin a, 0, cos a); local +Z of the tool points into the part
    loc = Location((cx, WIDTH / 2, cz)) * Rot(0, 180 + SLOPE, 0)
    part -= loc * Cylinder(INC_D / 2, 200, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part -= loc * Pos(0, 0, -1) * Cylinder(INC_CB_D / 2, INC_CB_DEPTH + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
