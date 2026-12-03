# SPDX-License-Identifier: Apache-2.0
# Modelled from the published drawing of planex2d exercise "Compression spring" (https://planex2d.org); the part itself is not covered by the drawing's licence.
"""Helical compression spring, closed and ground ends, right-hand.

The wire centre line is a variable-pitch helix on D = 16: one closed end coil
at each end and six active coils of pitch 6, spanning the free length (so the
closed end coils have pitch (40.8 - 6*6)/2 = 2.4). The pitch changes with a
short smooth blend (BLEND turns) so the path is tangent-continuous; the centre
line is a B-spline interpolated through densely sampled helix points. The
wire (Ø2) is swept along it and the ends are ground flat at z = 0 and
z = free length.

Frame: axis on Z, z = 0 on the lower ground face, both wire ends at +X.
"""
import math
from pathlib import Path
from build123d import (Edge, Wire, Vector, Plane, Circle, sweep, Box, Pos, Align, Solid, export_step)

D = 16.0                # mean diameter
WIRE_D = 2.0
TOTAL_COILS = 8
ACTIVE_COILS = 6
PITCH = 6.0             # active coils
FREE_LENGTH = 40.8
RIGHT_HAND = True
BLEND = 0.1             # pitch blend half-width, in turns (smooth transition end coil <-> active)
SAMPLES_PER_TURN = 48


def end_pitch():
    dead = (TOTAL_COILS - ACTIVE_COILS) / 2
    return (FREE_LENGTH - ACTIVE_COILS * PITCH) / (2 * dead)


def pitch_at(t):
    """Pitch (mm per turn) at turn count t, blended smoothly across the two junctions."""
    dead = (TOTAL_COILS - ACTIVE_COILS) / 2
    pe = end_pitch()

    def step(x):  # smooth 0->1 over [-BLEND, BLEND], odd-symmetric so the rise is preserved
        if x <= -BLEND:
            return 0.0
        if x >= BLEND:
            return 1.0
        u = (x + BLEND) / (2 * BLEND)
        return u * u * (3 - 2 * u)

    return pe + (PITCH - pe) * (step(t - dead) - step(t - (TOTAL_COILS - dead)))


def centre_points():
    n = TOTAL_COILS * SAMPLES_PER_TURN
    pts, z = [], 0.0
    dt = TOTAL_COILS / n
    r = D / 2
    s = 1 if RIGHT_HAND else -1
    for i in range(n + 1):
        t = i * dt
        if i > 0:
            # integrate the pitch with Simpson's rule over the step
            z += dt / 6 * (pitch_at(t - dt) + 4 * pitch_at(t - dt / 2) + pitch_at(t))
        a = s * 2 * math.pi * t
        pts.append(Vector(r * math.cos(a), r * math.sin(a), z))
    return pts


def build():
    path = Edge.make_spline(centre_points())
    start = path.position_at(0)
    tangent = path.tangent_at(0)
    profile = Plane(origin=start, z_dir=tangent) * Circle(WIRE_D / 2)
    wire = sweep(profile, path=path, is_frenet=True)
    ground = Box(4 * D, 4 * D, FREE_LENGTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return wire & ground, path.length


if __name__ == "__main__":
    part, L = build()
    print(f"end-coil pitch {end_pitch():.3f}, rise {centre_points()[-1].Z:.4f}, centre-line length {L:.4f}")
    out = Path(__file__).with_suffix(".step")
    export_step(part, str(out))
    print("wrote", out)
