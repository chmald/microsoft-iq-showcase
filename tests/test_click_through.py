"""Tests for the Microsoft IQ click-through.

Covers the scenario schema, the reusability guard (no example-domain words in shared code),
the offline guard, and an end-to-end retarget check that renders a second, unrelated scenario
through the unchanged engine with node.
"""
import html
import json
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLICK = ROOT / "samples" / "click-through"
ICONS = ROOT / "docs" / "assets" / "icons"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "retarget-scenario.js"
SHARED = ["index.html", "engine.js", "app.js", "styles.css"]

IQ_IDS = ["work", "fabric", "foundry", "web"]
VIEWS = {"intro", "ask", "plan", "lane", "answer", "composition", "takeaways"}
STEP_IDS = ["intro", "ask", "plan", "work", "fabric", "foundry", "web", "answer", "under-the-hood", "takeaways"]
LINK_HOSTS = {"learn.microsoft.com", "github.com"}
SVG_XMLNS = "http://www.w3.org/2000/svg"


def load_scenario(path):
    text = path.read_text(encoding="utf-8").strip()
    match = re.match(r"window\.IQ_SCENARIO\s*=", text)
    assert match, f"{path.name} must start with 'window.IQ_SCENARIO ='"
    body = text[match.end():].strip()
    assert body.endswith(";"), f"{path.name} must end with ';'"
    return json.loads(body[:-1])


def has_word(term, text):
    return re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", text, re.I) is not None


def lane_items(sc, iq_id):
    ev = sc["evidence"]
    return ev["fabric"]["facts"] if iq_id == "fabric" else ev[iq_id]


def evidence_ids(sc):
    ids = {item["id"] for iq in IQ_IDS for item in lane_items(sc, iq)}
    ids.add(sc["evidence"]["fabric"]["rule"]["id"])
    return ids


def icon_keys(sc):
    keys = {iq["icon"] for iq in sc["iqs"]}
    for iq in IQ_IDS:
        keys |= {item["icon"] for item in lane_items(sc, iq)}
    return keys


def validate(sc):
    """Return a list of schema problems for a scenario (empty when valid)."""
    problems = []

    def need(cond, msg):
        if not cond:
            problems.append(msg)

    top = ["meta", "guard", "iqs", "question", "plan", "evidence", "answer", "composition", "takeaways", "links", "steps"]
    for key in top:
        need(key in sc, f"missing top-level key {key}")
    if problems:
        return problems

    for key in ["title", "subtitle", "company", "persona", "syntheticNotice"]:
        need(sc["meta"].get(key), f"meta.{key} missing")
    terms = sc["guard"].get("domainTerms", [])
    need(len(terms) >= 12, "guard.domainTerms needs at least 12 terms")
    need(all(t == t.lower() and t.strip() for t in terms), "guard.domainTerms must be lowercase words")

    need([i["id"] for i in sc["iqs"]] == IQ_IDS, f"iqs must be exactly {IQ_IDS}")
    for iq in sc["iqs"]:
        for key in ["name", "color", "icon", "asks", "definition", "provides", "access", "notes"]:
            need(iq.get(key), f"iq {iq['id']}.{key} missing")
        need(re.fullmatch(r"#[0-9A-Fa-f]{6}", iq.get("color", "")), f"iq {iq['id']} color must be #RRGGBB")

    for p in sc["plan"]:
        need(p["iq"] in IQ_IDS and p["subquestion"], f"plan entry {p} does not resolve")
    need({p["iq"] for p in sc["plan"]} == set(IQ_IDS), "plan must cover every IQ")

    fabric = sc["evidence"]["fabric"]
    for iq in IQ_IDS:
        items = lane_items(sc, iq)
        need(len(items) >= 2, f"lane {iq} needs at least 2 evidence items")
        for item in items:
            for key in ["id", "kind", "icon", "title", "snippet", "meta", "cite"]:
                need(item.get(key), f"evidence {item.get('id')}.{key} missing")
    ids = [item["id"] for iq in IQ_IDS for item in lane_items(sc, iq)] + [fabric["rule"]["id"]]
    need(len(ids) == len(set(ids)), "evidence ids must be unique")
    for key in ["id", "title", "text", "meta", "cite"]:
        need(fabric["rule"].get(key), f"fabric.rule.{key} missing")
    need(fabric["action"].get("label") and fabric["action"].get("gated") is True, "fabric.action must be gated")

    nodes = {n["id"] for n in fabric["graph"]["nodes"]}
    need(len(nodes) >= 3, "fabric graph needs at least 3 nodes")
    for n in fabric["graph"]["nodes"]:
        need(isinstance(n["x"], (int, float)) and isinstance(n["y"], (int, float)), f"node {n['id']} needs numeric x/y")
    for e in fabric["graph"]["edges"]:
        need(e["from"] in nodes and e["to"] in nodes and e["label"], f"edge {e} references a missing node")

    known = evidence_ids(sc)
    need(sc["answer"]["summary"], "answer.summary missing")
    need(len(sc["answer"]["points"]) >= 2, "answer needs at least 2 points")
    for p in sc["answer"]["points"]:
        need(p["text"] and p["cites"], f"answer point {p} needs text and cites")
        need(all(c in known for c in p["cites"]), f"answer point cites unknown id: {p['cites']}")
    need(len(sc["answer"]["actions"]) == 3, "answer needs exactly 3 actions")
    for a in sc["answer"]["actions"]:
        need(a["gated"] is True, f"action {a['label']} must be gated behind approval")
        need(all(c in known for c in a["cites"]) and a["cites"], f"action cites unknown id: {a['cites']}")

    comp = sc["composition"]
    need(comp.get("statusNote") and comp.get("identityNote"), "composition needs statusNote and identityNote")
    need([p["id"] for p in comp["patterns"]] == ["A", "B"], "composition needs patterns A and B")
    for p in comp["patterns"]:
        refs = [t["iq"] for t in p.get("targets", [])] + [s["iq"] for s in p.get("sources", [])]
        refs += [p["hub"]["iq"]] if "hub" in p else []
        need(refs and all(r in IQ_IDS for r in refs), f"pattern {p['id']} references an unknown IQ")

    need([t["iq"] for t in sc["takeaways"]] == IQ_IDS, "takeaways need one entry per IQ, in order")

    for link in sc["links"]:
        u = urlparse(link["href"])
        need(u.scheme == "https" and u.hostname in LINK_HOSTS, f"link not allowed: {link['href']}")

    need([s["id"] for s in sc["steps"]] == STEP_IDS, f"steps must be {STEP_IDS}")
    for s in sc["steps"]:
        need(s["view"] in VIEWS and s["title"] and s["notes"], f"step {s['id']} invalid")
        if s["view"] == "lane":
            need(s.get("iq") in IQ_IDS, f"lane step {s['id']} needs a valid iq")

    for key in sorted(icon_keys(sc)):
        need((ICONS / f"{key}.svg").is_file(), f"icon file missing: {key}.svg")
    return problems


@pytest.fixture(scope="module")
def baseline():
    return load_scenario(CLICK / "scenario.js")


@pytest.fixture(scope="module")
def retarget():
    return load_scenario(FIXTURE)


@pytest.mark.parametrize("which", ["baseline", "retarget"])
def test_scenario_schema(which, request):
    assert validate(request.getfixturevalue(which)) == []


def test_icon_references_resolve_to_files(baseline):
    for key in icon_keys(baseline):
        assert (ICONS / f"{key}.svg").is_file(), key


def test_shared_files_hold_no_example_domain_words(baseline):
    terms = baseline["guard"]["domainTerms"]
    for name in SHARED:
        text = (CLICK / name).read_text(encoding="utf-8")
        hits = [t for t in terms if has_word(t, text)]
        assert not hits, f"{name} contains example-domain words: {hits}"


def test_shared_files_are_offline():
    for name in SHARED:
        text = (CLICK / name).read_text(encoding="utf-8").replace(SVG_XMLNS, "")
        assert not re.search(r"https?://", text), f"{name} references the network"
        assert "@import" not in text and "url(http" not in text, f"{name} imports remote assets"
    shell = (CLICK / "index.html").read_text(encoding="utf-8")
    assert not re.search(r"""(?:src|href)\s*=\s*["'](?:[a-z]+:)?//""", shell, re.I)
    for local in ["scenario.js", "engine.js", "app.js", "styles.css"]:
        assert re.search(rf"""(?:src|href)\s*=\s*["']{re.escape(local)}["']""", shell), f"index.html must load {local}"


def test_accessibility_contracts():
    shell = (CLICK / "index.html").read_text(encoding="utf-8")
    css = (CLICK / "styles.css").read_text(encoding="utf-8")
    assert '<html lang="en">' in shell and "aria-live" in shell and "<noscript>" in shell
    assert "prefers-reduced-motion" in css and ":focus-visible" in css


NODE_RENDER = r"""
const fs = require('fs');
const E = require(process.argv[1]);
const src = fs.readFileSync(process.argv[2], 'utf8')
  .replace(/^\s*window\.IQ_SCENARIO\s*=\s*/, '').replace(/;\s*$/, '');
const S = JSON.parse(src);
const pages = [];
for (let i = 0; i < E.stepCount(S); i++) pages.push(E.renderStep(S, i, { iconBase: 'icons/', notes: true }));
process.stdout.write(JSON.stringify(pages));
"""

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not on PATH; engine render checks need it")


def render_pages(scenario_path):
    out = subprocess.run(
        ["node", "-e", NODE_RENDER, str(CLICK / "engine.js"), str(scenario_path)],
        capture_output=True, text=True, timeout=60, check=True,
    )
    return json.loads(out.stdout)


def assert_clean_pages(pages, expected_steps):
    assert len(pages) == expected_steps
    for i, page in enumerate(pages, start=1):
        assert page.strip(), f"step {i} rendered empty"
        assert not re.search(r"undefined|\[object Object\]|\bNaN\b", page), f"step {i} has a placeholder leak"


@needs_node
def test_baseline_renders_every_step_cleanly(baseline):
    pages = render_pages(CLICK / "scenario.js")
    assert_clean_pages(pages, len(baseline["steps"]))
    assert baseline["question"] in html.unescape(pages[1])


@needs_node
def test_engine_retargets_to_another_domain(baseline, retarget):
    pages = render_pages(FIXTURE)
    assert_clean_pages(pages, len(retarget["steps"]))

    everything = html.unescape("\n".join(pages))
    assert retarget["question"] in html.unescape(pages[1])
    for iq in IQ_IDS:
        step = next(i for i, s in enumerate(retarget["steps"]) if s["view"] == "lane" and s["iq"] == iq)
        lane_page = html.unescape(pages[step])
        assert any(item["title"] in lane_page for item in lane_items(retarget, iq)), f"{iq} evidence missing from its lane step"

    leaked = [t for t in baseline["guard"]["domainTerms"] if has_word(t, everything)]
    assert not leaked, f"baseline example-domain words leaked into the retargeted render: {leaked}"
    own = [t for t in retarget["guard"]["domainTerms"] if has_word(t, everything)]
    assert len(own) >= 3, "the retargeted render should use the fixture's own vocabulary"
