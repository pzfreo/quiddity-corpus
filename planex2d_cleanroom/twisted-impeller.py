# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Impeller with twisted blades" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Impeller with twisted blades: back disc, hub with R14 root fillet and a
keyed bore, six blades lofted from a hub section (z = 5) to a top section
(z = 30) and trimmed by an R30 outer envelope.

Each blade section is a circular-arc centre line, 3 thick, with full-round
ends:
- hub section, z = 5: R50 centre line, arc centre on Ø60, from Ø44 to Ø116;
- top section, z = 30: R40 centre line from Ø70 to the same outer end point.
The two sections are joined by a ruled loft (edge to edge).

Frame: axis on Z, z = 0 on the back face, keyway on +Y; the first blade's
inner ends lie on +X.
"""
import math
from pathlib import Path
from build123d import (BuildSketch, BuildLine, Polyline, ThreePointArc, make_face, revolve, Axis,
                       Plane, Cylinder, Box, Face, Wire, Edge, Vector, Solid, Pos, Rot, Align,
                       export_step)

DISC_D = 120.0
DISC_T = 5.0
HUB_D = 32.0
HUB_H = 40.0            # overall, from the back face
HUB_FILLET = 14.0       # hub to disc
BORE_D = 16.0
KEY_W = 5.0             # keyway, read from the drawing (see NOTES)
KEY_TOP = 10.3
BLADES = 6
BLADE_T = 3.0
HUB_Z, TOP_Z = 5.0, 30.0
HUB_R, HUB_CENTRES_D, HUB_IN_D = 50.0, 60.0, 44.0
TOP_R, TOP_IN_D = 40.0, 70.0
OUT_D = 116.0           # outer ends of both sections
ENVELOPE_R = 30.0       # outer blade edge: R30 about (r = 35, z = 0) in the section
ENVELOPE_C = 35.0


def hub_centreline():
    rc, ri, ro, R = HUB_CENTRES_D / 2, HUB_IN_D / 2, OUT_D / 2, HUB_R
    c_ang = math.acos((rc * rc + ri * ri - R * R) / (2 * rc * ri))
    o_ang = c_ang - math.acos((rc * rc + ro * ro - R * R) / (2 * rc * ro))
    C = Vector(rc * math.cos(c_ang), rc * math.sin(c_ang))
    return C, R, Vector(ri, 0), Vector(ro * math.cos(o_ang), ro * math.sin(o_ang))


def top_centreline():
    _, _, _, Po = hub_centreline()
    Pi = Vector(TOP_IN_D / 2, 0)
    R = TOP_R
    m = (Pi + Po) * 0.5
    d = (Po - Pi).length
    n = Vector(-(Po - Pi).Y, (Po - Pi).X).normalized()   # left of Pi -> Po
    h = math.sqrt(R * R - (d / 2) ** 2)
    C = m + n * h                                          # centre on the same side as the hub section's
    return C, R, Pi, Po


def section_wire(C, R, Pi, Po, z):
    a0 = math.atan2(Pi.Y - C.Y, Pi.X - C.X)
    a1 = math.atan2(Po.Y - C.Y, Po.X - C.X)
    a1 = a0 + (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    am = (a0 + a1) / 2
    h = BLADE_T / 2
    p = lambda r, a: Vector(C.X + r * math.cos(a), C.Y + r * math.sin(a), z)
    ro_, ri_ = R + h, R - h
    cap = lambda P, a, s: Vector(P.X, P.Y, z) + Vector(math.cos(a), math.sin(a)).cross(Vector(0, 0, 1)) * (s * h)
    sgn = 1 if a1 > a0 else -1
    edges = [
        Edge.make_three_point_arc(p(ro_, a0), p(ro_, am), p(ro_, a1)),
        Edge.make_three_point_arc(p(ro_, a1), cap(Po, a1, -sgn), p(ri_, a1)),
        Edge.make_three_point_arc(p(ri_, a1), p(ri_, am), p(ri_, a0)),
        Edge.make_three_point_arc(p(ri_, a0), cap(Pi, a0, sgn), p(ro_, a0)),
    ]
    return Wire(edges), abs(a1 - a0) * R


def blade_loft():
    w0, _ = section_wire(*hub_centreline(), HUB_Z)
    w1, _ = section_wire(*top_centreline(), TOP_Z)
    return Solid.make_loft([w0, w1], ruled=True)


def build():
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    rd, rh, f = DISC_D / 2, HUB_D / 2, HUB_FILLET
    s = math.sqrt(0.5)
    with BuildSketch(Plane.XZ) as sk:
        with BuildLine():
            Polyline((0, 0), (rd, 0), (rd, DISC_T), (rh + f, DISC_T))
            ThreePointArc((rh + f, DISC_T), (rh + f - f * s, DISC_T + f - f * s), (rh, DISC_T + f))
            Polyline((rh, DISC_T + f), (rh, HUB_H), (0, HUB_H), (0, 0))
        make_face()
    body = revolve(sk.sketch, axis=Axis.Z)
    # envelope: flat at the top section height out to r = 35, then R30 about (35, 0)
    with BuildSketch(Plane.XZ) as env:
        with BuildLine():
            Polyline((0, 0), (ENVELOPE_C + ENVELOPE_R, 0))
            ThreePointArc((ENVELOPE_C + ENVELOPE_R, 0),
                          (ENVELOPE_C + ENVELOPE_R * s, ENVELOPE_R * s), (ENVELOPE_C, ENVELOPE_R))
            Polyline((ENVELOPE_C, ENVELOPE_R), (0, ENVELOPE_R), (0, 0))
        make_face()
    envelope = revolve(env.sketch, axis=Axis.Z)
    blade = blade_loft() & envelope
    for i in range(BLADES):
        body += Rot(0, 0, i * 360 / BLADES) * blade
    body -= Pos(0, 0, -1) * Cylinder(BORE_D / 2, HUB_H + 2, align=c)
    body -= Pos(0, 0, -1) * Box(KEY_W, KEY_TOP, HUB_H + 2, align=(Align.CENTER, Align.MIN, Align.MIN))
    return body


if __name__ == "__main__":
    L = blade_loft()
    print(f"one blade's loft volume {L.volume:.3f}")
    print("top centre", top_centreline()[0])
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
