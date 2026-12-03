# SPDX-License-Identifier: Apache-2.0
"""Write checks.json: the volume and centre of mass of every STEP file in this directory.

    uv run --with build123d python measure.py

The values are computed from the STEP files themselves, in each file's own frame, with
OpenCascade's GProp. The integration is adaptive (eps 1e-9), except for the three gear
solids (INTEGRATE_DEFAULT below), where adaptive integration is unreliable on the extruded
B-spline flanks and OpenCascade's default integration agrees with the exact section area to
about 0.001 %. The combined pump-rotors.step (two solids) has no volume row of its own.
"""
import json
from pathlib import Path

from build123d import import_step
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

INTEGRATE_DEFAULT = {"spur-gear", "pump-rotors-idler", "pump-rotors-drive"}
HERE = Path(__file__).resolve().parent


def measure(step):
    shape = import_step(str(step))
    props = GProp_GProps()
    if step.stem in INTEGRATE_DEFAULT:
        BRepGProp.VolumeProperties_s(shape.wrapped, props, False, False, False)
        method = "default"
    else:
        BRepGProp.VolumeProperties_s(shape.wrapped, props, 1e-9, False, False)
        method = "adaptive 1e-9"
    c = props.CentreOfMass()
    return {
        "file": step.name,
        "solids": len(shape.solids()),
        "volume_mm3": round(props.Mass(), 3),
        "centre_of_mass": [round(c.X(), 3) + 0.0, round(c.Y(), 3) + 0.0, round(c.Z(), 3) + 0.0],
        "integration": method,
    }


if __name__ == "__main__":
    rows = [measure(p) for p in sorted(HERE.glob("*.step")) if p.stem != "pump-rotors"]
    (HERE / "checks.json").write_text(json.dumps(rows, indent=1) + "\n")
