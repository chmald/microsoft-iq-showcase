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
    for script in (ROOT / "scripts").rglob("*.py"):
        for name in pattern.findall(script.read_text(encoding="utf-8")):
            if f"`{name}`" not in DOC:
                missing.add(f"{script.name}:{name}")
    assert not missing, f"environment variables missing from the configuration reference: {sorted(missing)}"


def test_script_options_are_documented():
    option = re.compile(r"""add_argument\(\s*["'](--[a-z][a-z0-9-]+)["']""")
    missing = set()
    for script in [*(ROOT / "scripts").rglob("*.py"), *(ROOT / "samples").rglob("*.py")]:
        for flag in option.findall(script.read_text(encoding="utf-8")):
            if f"`{flag}`" not in DOC:
                missing.add(f"{script.name}:{flag}")
    assert not missing, f"script options missing from the configuration reference: {sorted(missing)}"


LIVE = ROOT / "scripts" / "live"
APP = ROOT / "samples" / "live-app"
WRAPPER = (LIVE / "live-demo.ps1").read_text(encoding="utf-8")


def test_wrapper_parameters_and_values_are_documented():
    block = WRAPPER.split("param(", 1)[1].split("\n)", 1)[0]
    parameters = re.findall(r"\[(?:string|switch|int)\]\$([A-Za-z]+)", block)
    actions = re.search(r"ValidateSet\(([^)]*)\)\]\s*\[string\]\$Action", block).group(1)
    only = re.search(r"ValidateSet\(([^)]*)\)\]\s*\[string\]\$Only", block).group(1)
    values = re.findall(r"'([A-Za-z]+)'", actions + "," + only)
    missing = sorted({f"-{p}" for p in parameters if f"`-{p}`" not in DOC} | {v for v in values if f"`{v}`" not in DOC})
    assert len(parameters) >= 12 and len(values) >= 14
    assert not missing, f"live-demo.ps1 parameters or values missing from the configuration reference: {missing}"


def test_wrapper_azd_settings_and_environment_variables_are_documented():
    ordered = re.search(r"\$settings = \[ordered\]@\{(.*?)\n    \}", WRAPPER, re.S).group(1)
    settings = set(re.findall(r"^\s+([A-Z][A-Z0-9_]+)\s*=", ordered, re.M)) | set(re.findall(r"\$settings\.([A-Z][A-Z0-9_]+)\s*=", WRAPPER))
    child_env = set(re.findall(r"\$env:([A-Z][A-Z0-9_]+)\s*=", WRAPPER))
    assert len(settings) >= 8 and len(child_env) >= 8
    missing = sorted(name for name in settings | child_env if f"`{name}`" not in DOC)
    assert not missing, f"live-demo.ps1 settings missing from the configuration reference: {missing}"


def test_wrapper_identifier_keys_are_documented():
    read = set(re.findall(r"Get-Setting \$ids '([A-Za-z.]+)'", WRAPPER))
    written = set(re.findall(r"& \$set '([A-Za-z.]+)'", WRAPPER))
    missing = sorted(key for path in read | written for key in [path.split(".")[-1]] if f"`{key}`" not in DOC)
    assert len(read) >= 10 and len(written) >= 6
    assert not missing, f"identifier keys used by live-demo.ps1 missing from the configuration reference: {missing}"


def test_smoke_test_settings_and_data_files_are_documented():
    sources = ["smoke_test.py", "iq_common.py", "iq_lanes.py", "workiq_auth.py"]
    names = set()
    for source in sources:
        names |= set(re.findall(r"""setting\(\s*["']([A-Z][A-Z0-9_]+)["']""", (LIVE / source).read_text(encoding="utf-8")))
    names |= set(re.findall(r"""setting\(\s*["']([A-Z][A-Z0-9_]+)["']""", (APP / "server.py").read_text(encoding="utf-8")))
    files = ["live-demo.ps1", "expectations.json", "upstream.lock.json", "scenario.json", "work-iq-signin.local.json", *sources, "server.py"]
    missing = sorted([n for n in names if f"`{n}`" not in DOC] + [f for f in files if f not in DOC])
    assert len(names) >= 12
    assert not missing, f"live script settings or live files missing from the configuration reference: {missing}"


def test_expectation_fields_and_lock_keys_are_documented():
    lock = json.loads((LIVE / "upstream.lock.json").read_text(encoding="utf-8"))
    expectations = json.loads((LIVE / "expectations.json").read_text(encoding="utf-8"))
    checks = [check for group in ("foundryIq", "fabricIq", "fabricData", "fabricAgent", "workIq", "webIq") for check in expectations[group]]
    fields = {key for check in checks for key in check}
    fields |= {key for check in checks for value in check.values() if isinstance(value, dict) for key in value if check.get("type") == "rows" and key in ("file", "on", "label", "value")}
    fields |= {group for group in expectations if not group.startswith("_")}
    keys = {key for key in lock if not key.startswith("_")}
    missing = sorted(name for name in fields | keys if f"`{name}`" not in DOC)
    assert not missing, f"expectations.json fields or upstream.lock.json keys missing from the configuration reference: {missing}"


def test_live_app_scenario_keys_and_options_are_documented():
    scenario = json.loads((APP / "scenario.json").read_text(encoding="utf-8"))
    names = set(_keys({key: value for key, value in scenario.items() if key not in ("guard",)}))
    names |= {"guard", "domainTerms"}
    names -= {preset["id"] for preset in scenario["prompts"]}  # prompt ids are data, not field names
    names -= {key for key in names if key in scenario["defaults"]}  # lane names are documented in the lane table
    missing = sorted(name for name in names if f"`{name}`" not in DOC)
    assert {"meta", "defaults", "prompts", "options", "knowledgeBase", "mode", "tool", "argument", "path", "maxResults", "liveNotice"} <= names
    assert not missing, f"scenario.json fields missing from the configuration reference: {missing}"
