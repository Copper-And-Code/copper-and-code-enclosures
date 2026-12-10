# SPDX-License-Identifier: MIT
"""Command line: ``python -m cc_enclosures build <layout> --out build/``.

Builds every printable part of a layout, runs its checks, exports STEP, STL (and 3MF for parts
with more than one body) and writes ``manifest.json`` with the check results. Exit status:
0 all checks pass; 1 a check failed (files are still written, the manifest says ``"ready":
false``); 2 data missing or contradictory, or unknown layout (nothing is written).
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
from pathlib import Path

from importlib import import_module

from . import checks
from .export import export_part, remove_previous, write_manifest
from .model import DataConflict, MissingData
from .profile import X2D_PLA_START

LAYOUTS = {
    "coupon": "cc_enclosures.layouts.coupon",
    "coupon_button": "cc_enclosures.layouts.coupon_button",
    "fit_v13": "cc_enclosures.layouts.fit_v13",
    "front_v13": "cc_enclosures.layouts.front_v13",
    "front_v13_logo": "cc_enclosures.layouts.front_v13_logo",
    "tray_v13": "cc_enclosures.layouts.tray_v13",
    "desk_v13": "cc_enclosures.layouts.desk_v13",
    "desk_v13_logo": "cc_enclosures.layouts.desk_v13_logo",
    "usb_jig_v13": "cc_enclosures.layouts.usb_jig_v13",
    "wall_v13": "cc_enclosures.layouts.wall_v13",
    "wall_v13_logo": "cc_enclosures.layouts.wall_v13_logo",
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="cc_enclosures")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build, check and export a layout")
    b.add_argument("layout", help=f"one of: {', '.join(sorted(LAYOUTS))}")
    b.add_argument("--out", type=Path, default=Path("build"))
    b.add_argument("--bed-margin", type=float, default=None,
                   help="override the profile's bed margin, mm")
    sub.add_parser("list", help="list the layouts")
    a = ap.parse_args(argv)

    if a.cmd == "list":
        print("\n".join(sorted(LAYOUTS)))
        return 0

    profile = X2D_PLA_START
    if a.bed_margin is not None:
        profile = profile.with_(bed_margin=a.bed_margin)
    if a.layout not in LAYOUTS:
        print(f"unknown layout {a.layout!r}; known: {', '.join(sorted(LAYOUTS))}", file=sys.stderr)
        return 2
    try:
        parts, results = import_module(LAYOUTS[a.layout]).build(profile)
    except (MissingData, DataConflict) as e:
        print(f"{a.layout}: cannot build. {e}", file=sys.stderr)
        return 2
    out = a.out / a.layout
    ok = checks.all_ok(results)
    remove_previous(out)
    summaries = [export_part(p, out) for p in parts]
    write_manifest(summaries, out, [dataclasses.asdict(r) for r in results], ok)
    print(checks.report(results))
    print(f"{a.layout}: {'ready to print' if ok else 'NOT ready to print'} -> {out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
