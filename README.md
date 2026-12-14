# ops-studio-catalog

Scans `Repos/Day*` manifests to auto-generate a searchable 200-repo GitHub profile index.
A Python package for DevOps, observability, and release operations that runs locally, with a test suite designed to pass completely offline.

## Problem

A 200-repo studio needs one navigable index. This catalog scans every `DayN/<repo>` manifest, groups entries by day and track, and renders Markdown or JSON for a profile README.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Generate the Markdown index:

```bash
ops-studio-catalog . --output CATALOG.md
```

3. Search the catalog:

```bash
ops-studio-catalog . --query rag --format text
```

## Architecture

Each repo's `pyproject.toml` or `package.json` supplies name/description/stack. Days map to tracks (AI Reliability, Data & Infra, DevTools, MCP & Agents, RAG, Browser, Security, Ops). Output renders grouped Markdown links, JSON, or a text summary; `--query` filters across name, description, and track.

## Usage

```python
from ops_studio_catalog import scan_repos, search

entries = search(scan_repos("."), "router")
print(len(entries))
```

CLI flags: positional `root`, `--query`, `--format {markdown,json,text}`, and `--output/-o`.

## License

Apache-2.0. See [LICENSE](LICENSE).
