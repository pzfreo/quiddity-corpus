# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Corner block" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Corner block: rectangular block with one corner cut off by a plane.

Frame: x from the left end, y back from the front face, z up from the bottom.
The cut is at the front-top-right corner.
"""
from pathlib import Path
from build123d import Box, Align, Solid, Vector, Face, Shell, Wire, export_step

LENGTH = 80.0
DEPTH = 50.0
HEIGHT = 40.0
CUT_X = 30.0   # along the top-front edge from the right-hand end
CUT_Z = 15.0   # down the front-right edge from the top
CUT_Y = 20.0   # back along the top-right edge from the front


def build():
    part = Box(LENGTH, DEPTH, HEIGHT, align=(Align.MIN, Align.MIN, Align.MIN))
    corner = Vector(LENGTH, 0, HEIGHT)
    pts = [corner, corner + (-CUT_X, 0, 0), corner + (0, 0, -CUT_Z), corner + (0, CUT_Y, 0)]
    # tetrahedron at the corner
    faces = [Face(Wire.make_polygon([pts[a], pts[b], pts[c]], close=True))
             for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2))]
    tet = Solid(Shell(faces))
    return part - tet


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
