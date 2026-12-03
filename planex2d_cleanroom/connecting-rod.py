# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Connecting rod" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Connecting rod: big and small eyes joined by a tapered I-section shank
(pockets on both faces leaving 3 mm flanges and a 6 mm web).

Frame: big-eye axis on Z through the origin, small eye at +X, z = 0 the
middle plane.
"""
from pathlib import Path
from build123d import (BuildSketch, Circle, Polygon, Locations, Mode, fillet, extrude, Cylinder,
                       Pos, export_step)

CENTRES = 100.0
THICK = 16.0
BIG_OD, BIG_BORE = 50.0, 32.0
SMALL_OD, SMALL_BORE = 24.0, 14.0
# shank: straight sides, 20 wide at 40 from the big centre, 16 wide at 80
SHANK_W1, SHANK_X1 = 20.0, 40.0
SHANK_W2, SHANK_X2 = 16.0, 80.0
BIG_FILLET = 8.0
SMALL_FILLET = 5.0
FLANGE = 3.0            # pocket sides are the shank sides offset inward by 3
WEB = 6.0               # pockets leave a central web 6 thick
POCKET_END_BIG = 28.0   # pocket ends: R28 about the big centre, R15 about the small centre
POCKET_END_SMALL = 15.0
POCKET_CORNER = 2.5


def half_width(x, inset=0.0):
    """Half-width of the shank (optionally inset perpendicular to the side) at x."""
    slope = (SHANK_W2 - SHANK_W1) / 2 / (SHANK_X2 - SHANK_X1)
    h = SHANK_W1 / 2 + slope * (x - SHANK_X1)
    return h - inset * (1 + slope * slope) ** 0.5


def build():
    xa, xb = 0.0, CENTRES
    with BuildSketch() as outline:
        Circle(BIG_OD / 2)
        with Locations((CENTRES, 0)):
            Circle(SMALL_OD / 2)
        Polygon((xa, half_width(xa)), (xb, half_width(xb)), (xb, -half_width(xb)), (xa, -half_width(xa)),
                align=None)
        # the four concave corners where the shank sides meet the eyes
        concave = [v for v in outline.vertices() if 5 < v.X < 95]
        big = [v for v in concave if v.X < 50]
        small = [v for v in concave if v.X >= 50]
        fillet(big, BIG_FILLET)
        fillet(small, SMALL_FILLET)
    body = extrude(outline.sketch, amount=THICK / 2, both=True)

    with BuildSketch() as pocket:
        Polygon((0, half_width(0, FLANGE)), (CENTRES, half_width(CENTRES, FLANGE)),
                (CENTRES, -half_width(CENTRES, FLANGE)), (0, -half_width(0, FLANGE)), align=None)
        Circle(POCKET_END_BIG, mode=Mode.SUBTRACT)
        with Locations((CENTRES, 0)):
            Circle(POCKET_END_SMALL, mode=Mode.SUBTRACT)
        fillet(pocket.vertices(), POCKET_CORNER)
    depth = (THICK - WEB) / 2
    for z0 in (WEB / 2, -THICK / 2 - 1):
        body -= Pos(0, 0, z0) * extrude(pocket.sketch, amount=depth + 1)
    body -= Cylinder(BIG_BORE / 2, THICK + 2)
    body -= Pos(CENTRES, 0, 0) * Cylinder(SMALL_BORE / 2, THICK + 2)
    return body, outline.sketch, pocket.sketch


if __name__ == "__main__":
    part, o, p = build()
    print("outline area", round(o.area, 3), "pocket area", round(p.area, 3))
    out = Path(__file__).with_suffix(".step")
    export_step(part, str(out))
    print("wrote", out)
