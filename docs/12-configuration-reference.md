[README](../README.md) › [Documentation map](../README.md#documentation-map) › 12 Configuration reference

# 12 - Configuration reference: what you can change

<p>
<img src="./assets/icons/gear.svg" width="40" alt="Configuration"/>&nbsp;
<img src="./assets/icons/code.svg" width="40" alt="Scenario file"/>&nbsp;
<img src="./assets/icons/file.svg" width="40" alt="Click-through page"/>&nbsp;
<img src="./assets/icons/folder.svg" width="40" alt="Local identifiers"/>&nbsp;
<img src="./assets/icons/key-vault.svg" width="40" alt="Secrets stay out"/>&nbsp;
<img src="./assets/icons/toolbox.svg" width="40" alt="Tooling"/>
</p>

![Static only](./assets/badges/static-only.svg) ![Offline](./assets/badges/offline.svg) ![Docs and click-through](./assets/badges/docs-first.svg)

This page lists every value you can set in this pattern, so nobody has to read code to retarget the story, record a live environment or regenerate the visuals. There is one domain-specific file, the scenario. Everything else is optional local identifiers and tooling options. This pattern provisions nothing, so there are no deployment parameters. A guard test fails if a key, option or environment variable is missing from this page.

## At a glance

| | Where | What you change |
|---|---|---|
| <img src="./assets/icons/code.svg" width="24" alt=""/> | `samples/click-through/scenario.js` | The story: question, evidence, answer, links, steps. The only domain-specific file |
| <img src="./assets/icons/folder.svg" width="24" alt=""/> | `demo-ids.local.json` | Identifiers for your own live environment. Optional, gitignored |
| <img src="./assets/icons/toolbox.svg" width="24" alt=""/> | Script options and one environment variable | Diagram export, doc lint and badges |

## Where configuration lives

[![Configuration flow](./assets/configuration-flow.png)](./assets/configuration-flow.png)

<sub>Editable source: [`assets/configuration-flow.drawio`](./assets/configuration-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Configuration source | Feeds | Precedence |
|---|---|---|
| `scenario.js` | The click-through page and its presenter notes | None: each source feeds one consumer |
| `demo-ids.local.json` | Your own live-walkthrough notes | Never read by the page or by any script |
| `DRAWIO_EXE` and script options | The tooling | Command-line options win over defaults |

## The scenario file

`samples/click-through/scenario.js` assigns one JSON object to `window.IQ_SCENARIO`. It must stay strict JSON so tests can parse it. The shared engine, styles and page contain no example-domain words.

| Key | Type | What it controls |
|---|---|---|
| `meta` | object | Page title, subtitle, company and persona names, the synthetic notice and the simulated-action notice |
| `guard` | object | `domainTerms`: lowercase words that belong only to the example domain and must never appear in shared code |
| `iqs` | array of 4 | The four IQs: `id`, `name`, `color`, `icon`, `asks`, `definition`, `provides`, `access` and `notes` |
| `question` | string | The business question the user asks |
| `plan` | array | One sub-question per IQ |
| `evidence` | object | Evidence cards for each lane; the Fabric lane also has a graph, a rule, facts and a gated action |
| `answer` | object | The summary, cited points and gated actions |
| `composition` | object | The two composition patterns and the status and identity notes on the "under the hood" step |
| `takeaways` | array | One takeaway per IQ |
| `links` | array | Public documentation links shown on the last step |
| `steps` | array | The ten steps: `id`, `title`, `view`, `caption` and presenter `notes` |

<details><summary><b>Evidence item shape and constraints</b></summary>

Every evidence item has `id`, `kind`, `icon`, `title`, `snippet`, `meta` and `cite`. Rules the tests enforce:

- Every `cite` in `answer` points at an existing evidence id.
- Every `icon` names a file in `docs/assets/icons`.
- Every lane has at least two evidence items.
- Fabric graph edges point at existing nodes.
- `links` are `https` URLs on `learn.microsoft.com` or `github.com`.
- Exactly four IQs with the ids `work`, `fabric`, `foundry` and `web`.

</details>

## Live-environment identifiers

Copy `demo-ids.template.json` to `demo-ids.local.json` and fill in only what you need. Keys that start with an underscore are notes. Nothing reads this file automatically; it is a place to keep identifiers out of slides, chat and Git.

| Group | Key | Meaning |
|---|---|---|
| `tenant` | `tenantId` | The tenant you will sign in to |
| `tenant` | `subscriptionId` | The Azure subscription for Foundry IQ and Web IQ |
| `workIq` | `surface` | Which surface you will show: Microsoft 365 Copilot, Copilot Studio, Foundry or the CLI |
| `workIq` | `agentName` | The agent that has Work IQ |
| `workIq` | `notes` | Free text, for example the status line you quoted |
| `fabricIq` | `workspaceName` | The Fabric workspace |
| `fabricIq` | `capacityName` | The paid capacity |
| `fabricIq` | `ontologyName` | The ontology item |
| `fabricIq` | `dataAgentName` | The published data agent |
| `fabricIq` | `semanticModelName` | The Power BI semantic model |
| `foundryIq` | `projectEndpoint` | The Microsoft Foundry project endpoint |
| `foundryIq` | `searchServiceName` | The Azure AI Search service |
| `foundryIq` | `knowledgeBaseName` | The knowledge base |
| `foundryIq` | `agentName` | The agent connected to the knowledge base |
| `webIq` | `resourceName` | The Web IQ Azure resource |
| `webIq` | `appId` | The Web IQ AppID |
| `webIq` | `scopeName` | An optional scope collection |
| `scenario` | `file` | Path to the scenario file |
| `scenario` | `domain` | A label for the domain the scenario describes |

## Script options

| Script | Option | Default | Effect |
|---|---|---|---|
| `scripts/export_diagrams.py` | `--scale` | `2.0` | Export scale; 2 is crisp on high-DPI screens and slides |
| `scripts/export_diagrams.py` | `--border` | `20` | Border around the exported diagram, in pixels |
| `scripts/export_diagrams.py` | `--check` | off | Export nothing; exit 1 if any PNG is missing or older than its `.drawio` |
| `scripts/lint_doc_visuals.py` | `--root` | current folder | Repository root to lint |
| `scripts/lint_doc_visuals.py` | `--strict` | off | Treat warnings as errors |
| `scripts/lint_doc_visuals.py` | `--no-diagram` | none | Comma-separated doc file names exempt from the diagram rule |
| `scripts/lint_doc_visuals.py` | `--quiet` | off | Print only the summary and errors |
| `scripts/make_badges.py` | `--version` | none | Also write `version.svg` |
| `scripts/make_badges.py` | `--badge` | none | Add a badge as `NAME:LABEL:VALUE:COLOR`; repeatable |
| `scripts/make_badges.py` | `--no-standard` | off | Write only the `--badge` and `--version` badges |

## Environment variables

> [!NOTE]
> Only one environment variable exists, and it is optional. The scripts read no secrets, and none of them reads `demo-ids.local.json`.

| Variable | Read by | Meaning |
|---|---|---|
| `DRAWIO_EXE` | `scripts/export_diagrams.py` | Full path to the draw.io desktop program. When it is set and the file exists, it is used before the `PATH` and the standard install locations |

## Recipes

| Goal | What to do |
|---|---|
| Retarget the story to another domain | Edit `scenario.js`: `meta`, `question`, `plan`, `evidence`, `answer`, `takeaways`, `steps`; list the new domain's words in `guard.domainTerms`; run `uv run --with pytest pytest -q`; step through the page |
| Add or reword an IQ explanation | Edit the matching entry in `iqs` (`definition`, `asks`, `notes`); keep Microsoft's definitions verbatim where they are quoted |
| Change a status or add a source on the "under the hood" step | Edit `composition` and keep the status markers honest |
| Present from a deep link | Append `#step=3` to the page address |
| Edit a diagram | Open the `.drawio` in draw.io, save, then `python scripts/export_diagrams.py docs/assets` and look at the PNG |
| Regenerate the badges | `python scripts/make_badges.py docs/assets/badges --no-standard --version 1.0.0 --badge "work-iq:Microsoft IQ:Work IQ:#0078D4"`, then add one `--badge NAME:LABEL:VALUE:#RRGGBB` entry for each other file in `docs/assets/badges` |
| Use a custom draw.io install | Set `DRAWIO_EXE` to its full path before exporting |
| Record a live environment | Copy `demo-ids.template.json` to `demo-ids.local.json` and fill in your identifiers |

> [!IMPORTANT]
> Secrets are never configuration. Sign in with your own identity, keep API keys in a secret store, and never commit a populated identifiers file. `.gitignore` already excludes `demo-ids.local.json` and `*.local.*`.

---

Next: [README](../README.md) →

*Last updated: 2026-12-18*
