#!/usr/bin/env python3
"""
NEXUS 2090 Repository Validation Script
Checks README.md local asset references, SVG well-formedness, workflow YAML syntax, and secret hygiene.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
if not README.exists():
    README = ROOT / "readme.md"


def check_local_assets() -> list[str]:
    errors: list[str] = []
    text = README.read_text(encoding="utf-8")
    # Match src="..." and srcset="..." and markdown ![](...)
    paths = re.findall(r'(?:src|srcset)="([^"]+)"', text)
    paths += re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text)

    for p in paths:
        if p.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = ROOT / p.split("?")[0]
        if not target.exists():
            errors.append(f"Missing local asset referenced in README: {p}")
    return errors


def check_svgs() -> list[str]:
    errors: list[str] = []
    for svg in (ROOT / "assets").rglob("*.svg"):
        try:
            ET.parse(svg)
        except ET.ParseError as exc:
            errors.append(f"Invalid SVG XML in {svg.relative_to(ROOT)}: {exc}")
    return errors


def check_workflows() -> list[str]:
    errors: list[str] = []
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None

    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        content = wf.read_text(encoding="utf-8")
        if re.search(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", content):
            errors.append(f"Potential hardcoded token found in {wf.name}")
        if yaml is not None:
            try:
                yaml.safe_load(content)
            except Exception as exc:
                errors.append(f"YAML parse error in {wf.name}: {exc}")
    return errors


def main() -> int:
    all_errors = []
    all_errors.extend(check_local_assets())
    all_errors.extend(check_svgs())
    all_errors.extend(check_workflows())

    if all_errors:
        print("VALIDATION FAILED:")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print("NEXUS 2090 VALIDATION PASSED: All local assets, SVGs, and workflows verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
