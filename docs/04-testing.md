[README](../README.md) › [Documentation map](../README.md#documentation-map) › 04 Testing

# 04 - Testing: what is checked and what only you can check

<p>
<img src="./assets/icons/gear.svg" width="40" alt="Automated checks"/>&nbsp;
<img src="./assets/icons/file.svg" width="40" alt="Click-through page"/>&nbsp;
<img src="./assets/icons/folder.svg" width="40" alt="Diagrams"/>&nbsp;
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>
</p>

![Static only](./assets/badges/static-only.svg) ![Offline](./assets/badges/offline.svg) ![Synthetic](./assets/badges/synthetic.svg)

This page lists the automated checks that protect the click-through, the diagrams and the docs, and gives you prepared prompts and expected results for the live checks that only your tenant can run. Nothing in this pattern was run against a live Microsoft 365, Fabric, Foundry or Web IQ tenant, so every live row below is a checklist for you, not a result.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | Automated | Scenario schema, offline and reusability guards, a retarget test, configuration coverage and a visual lint for the docs. |
| <img src="./assets/icons/folder.svg" width="24" alt=""/> | Diagrams | Every `.drawio` has a fresh, reviewed PNG; `python scripts/export_diagrams.py docs/assets --check` fails on a stale one. |
| <img src="./assets/icons/alerts.svg" width="24" alt=""/> | Live | Four live checks, one per IQ, each with a prompt, an expected result and a pass or fail rule. |

## Test layers

[![Testing matrix](./assets/testing-matrix.png)](./assets/testing-matrix.png)

<sub>Editable source: [`assets/testing-matrix.drawio`](./assets/testing-matrix.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Layer | Command | What it proves |
|---|---|---|
| Scenario and click-through | `uv run --with pytest pytest tests/test_click_through.py -q` | The scenario parses and every reference resolves; the shared code has no example-domain words; the page makes no network calls; a different domain renders with nothing left over from the example |
| Configuration coverage | `uv run --with pytest pytest tests/test_configuration.py -q` | Every key, option and environment variable is documented in [12](./12-configuration-reference.md) |
| Doc visuals | `python scripts/lint_doc_visuals.py --strict` | Every page has icons, badges where status appears, a diagram, callouts, working links and anchors, and a footer |
| Diagram freshness | `python scripts/export_diagrams.py docs/assets --check` | No PNG is missing or older than its `.drawio` |
| Everything | `uv run --with pytest pytest -q` | The three test files together |

Without `uv`, install the test runner once (`pip install pytest`) and replace `uv run --with pytest pytest` with `python -m pytest`.

> [!NOTE]
> The retarget test needs Node.js. It renders every click-through step with a fixture scenario for a different domain and fails if any example-domain word survives. Without Node.js that one test is skipped and says so.

## What the click-through tests guard

| Guard | Failure it catches |
|---|---|
| Schema | A step, plan item or evidence card that points at something that does not exist |
| Citations | A citation chip with no matching evidence |
| Icons | A scenario that names an icon file that is not in `docs/assets/icons` |
| Offline | An accidental `http` reference, import or web font in the page code |
| Reusability | Example-domain words leaking into the shared engine, styles or page |
| Retarget | A second domain that still shows the first domain's wording |

## Live validation

No live evidence exists for this pattern, so nothing is marked live-tested. Use these checks in your own tenant. Tick a row only when you have seen the evidence on screen.

### Work IQ

| Prompt | Expected result | Pass when |
|---|---|---|
| Ask a Work IQ-enabled agent: "Summarize the latest messages about `<a topic you know exists in your mail>`" | An answer that cites items from the signed-in user's own mail or files | You can open each cited item yourself |
| Ask the same question as a colleague who cannot see that mail | No answer, or an answer without it | The result follows the colleague's access, not yours |

### Fabric IQ

| Prompt | Expected result | Pass when |
|---|---|---|
| "Which `<entities>` are at risk right now?" against your semantic model or ontology | Live values with the business meaning you defined | The numbers match the source report |
| Repeat through the generally available Fabric IQ MCP and then through an ontology path | Both answer, or you see which path is missing | You can state which path answered and its status |

### Foundry IQ

| Prompt | Expected result | Pass when |
|---|---|---|
| "What does our `<policy>` say about `<topic>`?" | A passage with a citation | The citation resolves to the right document |
| Ask as a user who should not see that document | The passage is absent | Trimming works end to end, including with the user token passed through |

### Web IQ

| Prompt | Expected result | Pass when |
|---|---|---|
| "What is the latest news about `<a current topic>`?" | Results with titles, URLs, timestamps and provenance | The timestamps are recent and the URLs resolve |
| Call the same query twice with different scopes | Different Web or News result sets | A named scope filters Web and News results as configured; it does not filter other answer types |

> [!IMPORTANT]
> An empty answer is not a failure by itself. Work IQ results follow the signed-in user, Fabric data agents run as the requesting user, and Foundry IQ trims only when ACLs and the user token are in place; Work IQ `retrieve` also needs billing and a spending policy. [05 - Troubleshooting](./05-troubleshooting.md) gives the order in which to check.

## Regression checklist

Run this after you edit a doc, a diagram or the scenario.

- [ ] `python scripts/lint_doc_visuals.py --strict` reports 0 errors and 0 warnings.
- [ ] `python scripts/export_diagrams.py docs/assets --check` reports no stale PNG.
- [ ] `uv run --with pytest pytest -q` passes.
- [ ] You looked at every changed PNG: no clipped text, no edge crossing a label, no blank icon box.
- [ ] You opened the README and two deep-dive pages in a Markdown preview and the icons, badges and alerts render.
- [ ] Every status you quote still matches its source page, and the page date in the doc is current.

| When you change | Re-run |
|---|---|
| A doc | Visual lint |
| A `.drawio` | Export, then look at the PNG |
| `scenario.js` | Click-through tests, then step through the page |
| A script option or the template | Configuration coverage |

---

Next: [05 - Troubleshooting](./05-troubleshooting.md) →

*Last updated: 2026-12-18*
