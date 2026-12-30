"""Command-line interface."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import scan_models


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="comfyui-model-scout",
        description="Create a read-only inventory of a ComfyUI models directory."
    )
    parser.add_argument("path", help="Path to the ComfyUI models directory")
    parser.add_argument("--duplicates", action="store_true",
                        help="Hash files and find exact duplicate contents")
    parser.add_argument("--json", metavar="FILE",
                        help="Write the complete report to a JSON file")
    parser.add_argument("--include-hidden", action="store_true",
                        help="Include hidden files and directories")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = scan_models(args.path, duplicates=args.duplicates,
                             include_hidden=args.include_hidden)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    print("ComfyUI Model Scout")
    print(f"Root: {report['root']}\n")
    print("Folders")
    if not report["folders"]:
        print("  No model files found.")
    for folder in report["folders"]:
        print(f"  {folder['name']:<24} {folder['files']:>6} files  "
              f"{folder['size']:>10}")
    summary = report["summary"]
    print(f"\nTotal: {summary['files']} files, {summary['size']}")
    print(f"Empty directories: {summary['empty_directories']}")
    if args.duplicates:
        print(f"Exact duplicate groups: {summary['duplicate_groups']}")
        for group in report["duplicate_groups"]:
            print("  - " + " | ".join(group["files"]))
    if report["errors"]:
        print(f"Read errors: {len(report['errors'])}")

    if args.json:
        output = Path(args.json).expanduser()
        try:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(report, indent=2), encoding="utf-8")
            print(f"\nJSON report saved to: {output}")
        except OSError as exc:
            print(f"Could not write JSON report: {exc}", file=sys.stderr)
            return 2
    return 0
