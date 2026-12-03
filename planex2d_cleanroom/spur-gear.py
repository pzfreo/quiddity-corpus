# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Spur gear" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Spur gear m2 z24, 20 degree pressure angle, no profile shift, with a hub
and a keyed bore.

Tooth flanks are involutes from the base circle to the tip, continued as
radial lines below the base circle, with an R0.8 fillet to the root circle.
Each involute is a B-spline interpolated through 80 exact involute points
(deviation from the true involute well below 1e-4 mm).

Frame: gear axis on Z, z = 0 on the gear's face opposite the hub, keyway on +Y,
one tooth centred on +Y.
"""
import math
from pathlib import Path
from build123d import (Wire, Edge, Face, Vector, Cylinder, Box, Pos, Rot, Align, extrude, export_step)

M = 2.0
Z = 24
ALPHA = 20.0                    # degrees
X_SHIFT = 0.0
ROOT_FILLET = 0.8
FACE_W = 20.0                   # gear face width
HUB_D = 40.0
HUB_H = 12.0                    # above the gear face
BORE_D = 20.0
KEY_W = 6.0
KEY_OVER = 22.8                 # far side of the bore to the keyway floor
DEDENDUM = 1.25 * M             # standard; gives the drawn root circle Ø43
INV_POINTS = 80


def inv(a):
    return math.tan(a) - a


def gear_numbers():
    a = math.radians(ALPHA)
    r = M * Z / 2
    rb = r * math.cos(a)
    ra = r + M * (1 + X_SHIFT)
    rf = r - DEDENDUM + X_SHIFT * M
    half_tooth_pitch = (math.pi / 2 + 2 * X_SHIFT * math.tan(a)) / Z   # half tooth angle at the pitch circle
    half_base = half_tooth_pitch + inv(a)                               # half tooth angle at the base circle
    return r, rb, ra, rf, half_base


def polar(r, ang):
    return Vector(r * math.cos(ang), r * math.sin(ang), 0)


def space_face():
    """Closed face of one tooth space, centred on the +X axis."""
    r, rb, ra, rf, half_base = gear_numbers()
    pitch = 2 * math.pi / Z
    beta = -(pitch / 2 - half_base)          # base-circle angle of the lower flank (tooth below the space)

    def flank(sign):
        # involute of the flank at base angle sign*beta, running from the base circle to the tip
        pts = []
        for i in range(INV_POINTS + 1):
            rr = rb + (ra + 0.02 - rb) * (i / INV_POINTS) ** 1.5
            ar = math.acos(min(1.0, rb / rr))
            pts.append(polar(rr, sign * (beta - inv(ar))))
        return pts

    rc = rf + ROOT_FILLET                     # fillet centre radius
    gamma = beta + math.asin(ROOT_FILLET / rc)
    c = polar(rc, gamma)
    t_line = polar(rc * math.cos(gamma - beta), beta)
    t_root = polar(rf, gamma)
    corner = polar(rf, beta)
    mid = c + (corner - c).normalized() * ROOT_FILLET

    def mirror(v):
        return Vector(v.X, -v.Y, 0)

    lo = flank(1)
    hi = flank(-1)
    edges = []
    edges.append(Edge.make_spline(list(reversed(lo))))                 # tip -> base, lower flank
    edges.append(Edge.make_line(lo[0], t_line))                         # radial line below the base circle
    edges.append(Edge.make_three_point_arc(t_line, mid, t_root))       # root fillet
    edges.append(Edge.make_three_point_arc(t_root, polar(rf, 0), mirror(t_root)))  # root circle
    edges.append(Edge.make_three_point_arc(mirror(t_root), mirror(mid), mirror(t_line)))
    edges.append(Edge.make_line(mirror(t_line), hi[0]))
    edges.append(Edge.make_spline(hi))                                  # base -> tip, upper flank
    # close the space outside the tip circle
    out_hi = polar(ra + 1, math.atan2(hi[-1].Y, hi[-1].X))
    out_lo = polar(ra + 1, math.atan2(lo[-1].Y, lo[-1].X))
    edges.append(Edge.make_line(hi[-1], out_hi))
    edges.append(Edge.make_line(out_hi, out_lo))
    edges.append(Edge.make_line(out_lo, lo[-1]))
    return Face(Wire(edges))


def build():
    r, rb, ra, rf, half_base = gear_numbers()
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    gear = Cylinder(ra, FACE_W, align=c)
    sp = extrude(space_face(), FACE_W + 2, dir=(0, 0, 1))
    pitch = 360.0 / Z
    for i in range(Z):
        # tooth centred on +Y (90 deg): spaces at 90 + pitch/2 + i*pitch
        gear -= Pos(0, 0, -1) * Rot(0, 0, 90 + pitch / 2 + i * pitch) * sp
    gear += Pos(0, 0, FACE_W - 0.01) * Cylinder(HUB_D / 2, HUB_H + 0.01, align=c)
    total = FACE_W + HUB_H
    gear -= Pos(0, 0, -1) * Cylinder(BORE_D / 2, total + 2, align=c)
    gear -= Pos(0, 0, -1) * Box(KEY_W, KEY_OVER - BORE_D / 2, total + 2, align=(Align.CENTER, Align.MIN, Align.MIN))
    return gear


def span_over_teeth(k=3):
    """Base-tangent length W over k teeth (check value)."""
    a = math.radians(ALPHA)
    return M * math.cos(a) * ((k - 0.5) * math.pi + Z * inv(a)) + 2 * X_SHIFT * M * math.sin(a)


if __name__ == "__main__":
    r, rb, ra, rf, hb = gear_numbers()
    print(f"d={2*r} db={2*rb:.4f} da={2*ra} df={2*rf} W3={span_over_teeth():.6f}")
    out = Path(__file__).with_suffix(".step")
    export_step(build(), str(out))
    print("wrote", out)
