"""Scan Repos/Day* manifests into a searchable studio catalog index."""

from __future__ import annotations

import json
import re
from pathlib import Path

TRACK_BY_DAY = {
    1: "AI Reliability",
    2: "AI Reliability",
    3: "AI Reliability",
    4: "AI Reliability",
    5: "AI Reliability",
    6: "Data & Infra",
    7: "Data & Infra",
    8: "Data & Infra",
    9: "Data & Infra",
    10: "Data & Infra",
    11: "Data & Infra",
    12: "Data & Infra",
    13: "DevTools",
    14: "DevTools",
    15: "DevTools",
    16: "DevTools",
    17: "DevTools",
    18: "DevTools",
    19: "DevTools",
    20: "DevTools",
    21: "MCP & Agents",
    22: "MCP & Agents",
    23: "MCP & Agents",
    24: "MCP & Agents",
    25: "RAG",
    26: "RAG",
    27: "RAG",
    28: "RAG",
    29: "Browser",
    30: "Browser",
    31: "Browser",
    32: "Browser",
    33: "Security",
    34: "Security",
    35: "Security",
    36: "Security",
    37: "Ops",
    38: "Ops",
    39: "Ops",
    40: "Ops",
}


def _day_number(name):
    match = re.match(r"Day(\d+)$", str(name))
    return int(match.group(1)) if match else None


def _read_manifest(repo):
    pyproject = repo / "pyproject.toml"
    package = repo / "package.json"
    if pyproject.exists():
        text = pyproject.read_text(encoding="utf-8", errors="ignore")
        name_match = re.search(r'^\s*name\s*=\s*"([^"]+)"', text, re.M)
        desc_match = re.search(r'^\s*description\s*=\s*"([^"]*)"', text, re.M)
        return {
            "name": name_match.group(1) if name_match else repo.name,
            "description": desc_match.group(1) if desc_match else "",
            "stack": "python",
            "manifest": "pyproject.toml",
        }
    if package.exists():
        data = json.loads(package.read_text(encoding="utf-8", errors="ignore") or "{}")
        return {
            "name": data.get("name", repo.name),
            "description": data.get("description", ""),
            "stack": "typescript",
            "manifest": "package.json",
        }
    return {"name": repo.name, "description": "", "stack": "unknown", "manifest": ""}


def scan_repos(root):
    base = Path(root)
    repos_root = base / "Repos" if (base / "Repos").is_dir() else base
    entries = []
    for day_dir in sorted(repos_root.glob("Day*")):
        day = _day_number(day_dir.name)
        if day is None or not day_dir.is_dir():
            continue
        for repo in sorted(p for p in day_dir.iterdir() if p.is_dir()):
            info = _read_manifest(repo)
            entries.append(
                {
                    "day": day,
                    "track": TRACK_BY_DAY.get(day, "Studio"),
                    "repo": repo.name,
                    "path": f"Repos/Day{day}/{repo.name}",
                    "stack": info["stack"],
                    "description": info["description"],
                    "manifest": info["manifest"],
                }
            )
    entries.sort(key=lambda e: (e["day"], e["repo"]))
    return entries


def search(entries, query=""):
    needle = str(query or "").lower()
    if not needle:
        return list(entries)
    return [
        e
        for e in entries
        if needle in (e["repo"] + " " + e["description"] + " " + e["track"]).lower()
    ]


def summarize(entries):
    by_track = {}
    by_stack = {}
    for entry in entries or []:
        by_track[entry["track"]] = by_track.get(entry["track"], 0) + 1
        by_stack[entry["stack"]] = by_stack.get(entry["stack"], 0) + 1
    return {"total": len(entries or []), "by_track": by_track, "by_stack": by_stack}


def render_markdown(entries, title="Studio Catalog"):
    lines = [f"# {title}", "", f"{len(entries)} repos.", ""]
    current_day = None
    for entry in entries:
        if entry["day"] != current_day:
            current_day = entry["day"]
            lines.append(f"## Day {current_day} — {entry['track']}")
            lines.append("")
        desc = entry["description"] or "—"
        lines.append(f"- [`{entry['repo']}`]({entry['path']}) ({entry['stack']}) — {desc}")
    lines.append("")
    return "\n".join(lines)


def render_json(entries):
    return json.dumps({"count": len(entries), "repos": entries}, indent=2)
