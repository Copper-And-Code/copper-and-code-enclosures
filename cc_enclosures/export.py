# SPDX-License-Identifier: MIT
"""Export of the printable parts (E0.4).

Per part: STEP for CAD, STL for the slicer. Parts with more than one body (a face with the logo
inlay, R6) also get a 3MF holding each body as its own named, coloured object, so the slicer can
give the logo a second filament with no change to the model.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from build123d import Color, Mesher, export_step, export_stl

from .printed import PrintedPart

MANIFEST = "manifest.json"


def export_part(part: PrintedPart, out: Path) -> dict:
    """Write ``<name>.step``, ``<name>.stl`` and, with two bodies or more, ``<name>.3mf``.

    Returns a summary (files, volume, bounding box) used by the reproducibility check.
    """
    out.mkdir(parents=True, exist_ok=True)
    shape = part.combined()
    files = []
    step = out / f"{part.name}.step"
    stl = out / f"{part.name}.stl"
    export_step(shape, step)
    export_stl(shape, stl)
    files += [step.name, stl.name]
    if len(part.bodies) > 1:
        mesher = Mesher()
        for body_name, solid in part.bodies.items():
            # a copy, so label and colour do not touch the input. Not ``moved(location)``:
            # that applies the location a second time.
            body = copy.copy(solid)
            body.label = body_name
            if body_name in part.colors:
                body.color = Color(part.colors[body_name])
            mesher.add_shape(body, part_number=body_name)
        threemf = out / f"{part.name}.3mf"
        mesher.write(threemf)
        files.append(threemf.name)
    bb = shape.bounding_box()
    return {
        "part": part.name,
        "count": part.count,
        "files": files,
        "bodies": sorted(part.bodies),
        "volume_mm3": round(float(sum(s.volume for s in part.bodies.values())), 3),
        "bbox_mm": [round(v, 3) for v in (bb.size.X, bb.size.Y, bb.size.Z)],
        "stl_sha256": hashlib.sha256(stl.read_bytes()).hexdigest(),
    }


def write_manifest(summaries: list[dict], out: Path, checks: list[dict] | None = None,
                   ready: bool | None = None) -> Path:
    """``manifest.json``: the parts written, the checks run on them and whether all passed.

    ``ready`` false means the files are there to look at, not to print.
    """
    path = out / MANIFEST
    data = {"ready": ready, "checks": checks or [], "parts": summaries}
    path.write_text(json.dumps(data, indent=2) + "\n")
    return path


def remove_previous(out: Path) -> list[str]:
    """Delete the files the last build listed in its manifest, and nothing else in ``out``.

    Keeps a folder from holding parts of an earlier build beside the new ones, without touching
    anything the owner saved there (a slicer project, notes).
    """
    path = out / MANIFEST
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text())
    except ValueError:
        return []
    parts = data.get("parts", []) if isinstance(data, dict) else data
    removed = []
    for part in parts:
        for name in part.get("files", []):
            f = out / name
            if Path(name).name == name and f.is_file():
                f.unlink()
                removed.append(name)
    path.unlink()
    return removed
