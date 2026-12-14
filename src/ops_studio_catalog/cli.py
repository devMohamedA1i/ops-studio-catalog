"""CLI for ops-studio-catalog."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import render_json, render_markdown, scan_repos, search, summarize


def build_parser():
    p = argparse.ArgumentParser(
        prog="ops-studio-catalog", description="Build a studio repo catalog."
    )
    p.add_argument(
        "root", nargs="?", type=Path, default=Path("."), help="studio root containing Repos/"
    )
    p.add_argument("--query", default="", help="filter by repo name, description, or track")
    p.add_argument("--format", choices=["markdown", "json", "text"], default="markdown")
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        entries = search(scan_repos(args.root), args.query)
        if args.format == "json":
            text = render_json(entries)
        elif args.format == "text":
            stats = summarize(entries)
            lines = [f"total={stats['total']}"]
            for track, count in sorted(stats["by_track"].items()):
                lines.append(f"{track}: {count}")
            text = "\n".join(lines)
        else:
            text = render_markdown(entries)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote {len(entries)} repos to {args.output}")
        else:
            sys.stdout.write(text if text.endswith("\n") else text + "\n")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
