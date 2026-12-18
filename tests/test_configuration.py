"""Configuration guard: every configurable value must be documented in docs/12-configuration-reference.md."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = (ROOT / "docs" / "12-configuration-reference.md").read_text(encoding="utf-8")


def _keys(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key.startswith("_"):
                continue
            yield key
            yield from _keys(value)


def _scenario():
    raw = (ROOT / "samples" / "click-through" / "scenario.js").read_text(encoding="utf-8")
    body = raw.split("=", 1)[1].strip().rstrip(";")
    return json.loads(body)


def test_template_keys_are_documented():
    template = json.loads((ROOT / "demo-ids.template.json").read_text(encoding="utf-8"))
    missing = sorted({k for k in _keys(template) if f"`{k}`" not in DOC})
    assert not missing, f"demo-ids.template.json keys missing from the configuration reference: {missing}"


def test_scenario_top_level_keys_are_documented():
    missing = sorted(k for k in _scenario() if f"`{k}`" not in DOC)
    assert not missing, f"scenario.js keys missing from the configuration reference: {missing}"


def test_script_environment_variables_are_documented():
    pattern = re.compile(r"""os\.(?:environ\.get|getenv|environ)\(?\[?\s*["']([A-Z][A-Z0-9_]+)["']""")
    missing = set()
    for script in (ROOT / "scripts").glob("*.py"):
        for name in pattern.findall(script.read_text(encoding="utf-8")):
            if f"`{name}`" not in DOC:
                missing.add(f"{script.name}:{name}")
    assert not missing, f"environment variables missing from the configuration reference: {sorted(missing)}"


def test_script_options_are_documented():
    option = re.compile(r"""add_argument\(\s*["'](--[a-z][a-z0-9-]+)["']""")
    missing = set()
    for script in (ROOT / "scripts").glob("*.py"):
        for flag in option.findall(script.read_text(encoding="utf-8")):
            if f"`{flag}`" not in DOC:
                missing.add(f"{script.name}:{flag}")
    assert not missing, f"script options missing from the configuration reference: {sorted(missing)}"
