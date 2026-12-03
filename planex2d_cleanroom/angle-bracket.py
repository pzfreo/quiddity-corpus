# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Angle bracket" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Angle bracket: L-section with an inner R6 fillet, a central triangular rib
and two holes in each leg.

Frame: y back from the outer face of the upright (the front), z up from the
underside of the base, x across the width, centred.
"""
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Polyline, Line, RadiusArc, make_face, extrude,
                       Plane, Cylinder, Pos, Rot, Align, export_step)

WIDTH = 50.0
T = 8.0                 # wall thickness of both legs
BASE_LEN = 80.0         # along Y from the front face
UPRIGHT_H = 60.0        # from the underside of the base
FILLET_R = 6.0          # inner corner
RIB_T = 6.0
RIB_LEG = 40.0          # rib legs measured from the inner faces
HOLE_D = 9.0
HOLE_PITCH = 30.0
UPRIGHT_HOLE_Z = 40.0   # from the underside of the base
BASE_HOLE_Y = 55.0      # from the front face


def build():
    r = FILLET_R
    # L profile in the YZ plane (sketch x = Y, sketch y = Z)
    with BuildSketch(Plane.YZ) as sk:
        with BuildLine():
            Polyline((T, UPRIGHT_H), (0, UPRIGHT_H), (0, 0), (BASE_LEN, 0), (BASE_LEN, T), (T + r, T))
            RadiusArc((T + r, T), (T, T + r), r)  # concave fillet, centre at (T + r, T + r)
            Line((T, T + r), (T, UPRIGHT_H))
        make_face()
    part = extrude(sk.sketch, amount=WIDTH / 2, both=True)
    with BuildSketch(Plane.YZ) as rib:
        with BuildLine():
            Polyline((T, T), (T + RIB_LEG, T), (T, T + RIB_LEG), close=True)
        make_face()
    part += extrude(rib.sketch, amount=RIB_T / 2, both=True)
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    for x in (-HOLE_PITCH / 2, HOLE_PITCH / 2):
        part -= Pos(x, BASE_HOLE_Y, -1) * Cylinder(HOLE_D / 2, T + 2, align=c)
        part -= Pos(x, -1, UPRIGHT_HOLE_Z) * Rot(-90, 0, 0) * Cylinder(HOLE_D / 2, T + 2, align=c)
    return part


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
