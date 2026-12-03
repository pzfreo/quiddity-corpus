# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Impeller" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Open impeller: back disc, hub with keyed bore and R5 root fillet, six
circular-arc blades (R50 centre line, 3 thick, full-round ends) whose tops
fall linearly from 20 at the inner end to 13 at the outer end.

Frame: axis on Z, z = 0 on the back face, keyway on +Y; the first blade's
inner end lies on +X.
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Polyline, Line, ThreePointArc, make_face, revolve,
                       extrude, Axis, Plane, Cylinder, Box, Circle, Face, Wire, Edge, Vector, Pos, Rot,
                       Align, export_step)

DISC_D = 120.0
DISC_T = 5.0
HUB_D = 32.0
HUB_H = 30.0            # overall, from the back face
HUB_FILLET = 5.0
BORE_D = 16.0
KEY_W = 5.0             # keyway, read from the drawing (see NOTES)
KEY_TOP = 10.3          # keyway floor from the axis (read from the drawing)
BLADES = 6
BLADE_T = 3.0
BLADE_R = 50.0          # blade centre-line radius
BLADE_CENTRES_D = 60.0  # blade arc centres lie on Ø60
BLADE_IN_D = 44.0       # inner end (centre of the end round) on Ø44
BLADE_OUT_D = 116.0     # outer end on Ø116
BLADE_TOP_IN = 20.0     # blade top above the back face at the inner end
BLADE_TOP_OUT = 13.0    # ... and at the outer end


def blade_geometry():
    """Arc centre and the two end points of the first blade's centre line."""
    rc, ri, ro, R = BLADE_CENTRES_D / 2, BLADE_IN_D / 2, BLADE_OUT_D / 2, BLADE_R
    psi_i = math.acos((rc * rc + ri * ri - R * R) / (2 * rc * ri))   # angle O: inner end -> arc centre
    c_ang = psi_i                                                    # inner end on +X, centre at +psi_i
    psi_o = math.acos((rc * rc + ro * ro - R * R) / (2 * rc * ro))
    o_ang = c_ang - psi_o
    C = Vector(rc * math.cos(c_ang), rc * math.sin(c_ang), 0)
    Pi = Vector(ri, 0, 0)
    Po = Vector(ro * math.cos(o_ang), ro * math.sin(o_ang), 0)
    return C, Pi, Po


def blade_face():
    C, Pi, Po = blade_geometry()
    a0 = math.atan2(Pi.Y - C.Y, Pi.X - C.X)
    a1 = math.atan2(Po.Y - C.Y, Po.X - C.X)
    d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi   # short way round
    a1 = a0 + d
    am = (a0 + a1) / 2
    h = BLADE_T / 2
    p = lambda r, a: C + Vector(r * math.cos(a), r * math.sin(a), 0)
    ro_, ri_ = BLADE_R + h, BLADE_R - h
    edges = [
        Edge.make_three_point_arc(p(ro_, a0), p(ro_, am), p(ro_, a1)),
        Edge.make_three_point_arc(p(ro_, a1), Po + (Po - C).normalized().cross(Vector(0, 0, 1)) * -h, p(ri_, a1)),
        Edge.make_three_point_arc(p(ri_, a1), p(ri_, am), p(ri_, a0)),
        Edge.make_three_point_arc(p(ri_, a0), Pi + (Pi - C).normalized().cross(Vector(0, 0, 1)) * h, p(ro_, a0)),
    ]
    return Face(Wire(edges)), abs(a1 - a0) * BLADE_R


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    # disc + hub + R5 fillet as one revolved section
    rd, rh, f = DISC_D / 2, HUB_D / 2, HUB_FILLET
    s = math.sqrt(0.5)
    with BuildSketch(Plane.XZ) as sk:
        with BuildLine():
            Polyline((0, 0), (rd, 0), (rd, DISC_T), (rh + f, DISC_T))
            ThreePointArc((rh + f, DISC_T), (rh + f - f * s, DISC_T + f - f * s), (rh, DISC_T + f))
            Polyline((rh, DISC_T + f), (rh, HUB_H), (0, HUB_H), (0, 0))
        make_face()
    body = revolve(sk.sketch, axis=Axis.Z)
    # blade tops: cone through (r_in, top_in) and (r_out, top_out), flat inside r_in
    ri, ro = BLADE_IN_D / 2, BLADE_OUT_D / 2
    slope = (BLADE_TOP_OUT - BLADE_TOP_IN) / (ro - ri)
    r_end = rd + 5
    with BuildSketch(Plane.XZ) as env:
        with BuildLine():
            Polyline((0, 0), (r_end, 0), (r_end, BLADE_TOP_IN + slope * (r_end - ri)),
                     (ri, BLADE_TOP_IN), (0, BLADE_TOP_IN), (0, 0))
        make_face()
    envelope = revolve(env.sketch, axis=Axis.Z)
    bf, length = blade_face()
    blade = Pos(0, 0, DISC_T - 0.01) * extrude(bf, BLADE_TOP_IN, dir=(0, 0, 1))
    for i in range(BLADES):
        body += (Rot(0, 0, i * 360 / BLADES) * blade) & envelope
    body -= Pos(0, 0, -1) * Cylinder(BORE_D / 2, HUB_H + 2, align=c)
    body -= Pos(0, 0, -1) * Box(KEY_W, KEY_TOP, HUB_H + 2, align=(Align.CENTER, Align.MIN, Align.MIN))
    return body, length


if __name__ == "__main__":
    part, L = build()
    print(f"blade centre-line length {L:.6f}")
    out = Path(__file__).with_suffix(".step")
    export_step(part, str(out))
    print("wrote", out)
