from ops_studio_catalog import render_markdown, scan_repos, search
from ops_studio_catalog.cli import main


def make_studio(root):
    day1 = root / "Repos" / "Day1" / "ai-foo"
    day1.mkdir(parents=True)
    (day1 / "pyproject.toml").write_text('[project]\nname = "ai-foo"\ndescription = "Foo helper"\n')
    day21 = root / "Repos" / "Day21" / "mcp-bar"
    day21.mkdir(parents=True)
    (day21 / "package.json").write_text('{"name": "mcp-bar", "description": "Bar tool"}')
    return root


def test_scan(tmp_path):
    entries = scan_repos(make_studio(tmp_path))
    assert [e["repo"] for e in entries] == ["ai-foo", "mcp-bar"]
    assert entries[0]["stack"] == "python"
    assert entries[1]["track"] == "MCP & Agents"


def test_search_and_markdown(tmp_path):
    entries = scan_repos(make_studio(tmp_path))
    assert [e["repo"] for e in search(entries, "foo")] == ["ai-foo"]
    md = render_markdown(entries)
    assert "## Day 1" in md and "## Day 21" in md


def test_cli(tmp_path, capsys):
    make_studio(tmp_path)
    assert main([str(tmp_path), "--format", "json"]) == 0
    assert '"count": 2' in capsys.readouterr().out
