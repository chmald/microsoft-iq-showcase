# Microsoft IQ Showcase

<p align="center">
  <img src="./docs/assets/icons/m365-people.svg" width="40" alt="Work IQ">
  <img src="./docs/assets/icons/fabric.svg" width="40" alt="Fabric IQ">
  <img src="./docs/assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ">
  <img src="./docs/assets/icons/web-globe.svg" width="40" alt="Web IQ">
  <img src="./docs/assets/icons/copilot.svg" width="40" alt="Microsoft 365 Copilot">
  <img src="./docs/assets/icons/copilot-studio.svg" width="40" alt="Copilot Studio">
  <img src="./docs/assets/icons/foundry-agent-service.svg" width="40" alt="Foundry Agent Service">
  <img src="./docs/assets/icons/agent-365.svg" width="40" alt="Agent 365">
</p>

<p align="center">
  <img src="./docs/assets/badges/version.svg" alt="pattern: v1.1.0">
  <img src="./docs/assets/badges/docs-first.svg" alt="pattern: docs and click-through">
  <img src="./docs/assets/badges/offline.svg" alt="click-through: offline">
  <img src="./docs/assets/badges/one-command.svg" alt="deploy: one command">
  <img src="./docs/assets/badges/sample-data.svg" alt="data: Microsoft sample data">
  <img src="./docs/assets/badges/live-tested-iqs.svg" alt="live-tested: Foundry IQ and Fabric IQ">
  <img src="./docs/assets/badges/not-live-tested-iqs.svg" alt="not live-tested: Work IQ and Web IQ">
  <img src="./docs/assets/badges/work-iq.svg" alt="Microsoft IQ: Work IQ">
  <img src="./docs/assets/badges/fabric-iq.svg" alt="Microsoft IQ: Fabric IQ">
  <img src="./docs/assets/badges/foundry-iq.svg" alt="Microsoft IQ: Foundry IQ">
  <img src="./docs/assets/badges/web-iq.svg" alt="Microsoft IQ: Web IQ">
</p>

> [!WARNING]
> **For testing and demonstration purposes only.** This is an independent explainer built from public Microsoft documentation and announcements, provided "as is" under the [MIT License](LICENSE). It is not official Microsoft guidance or a Microsoft product. Product names, statuses and prerequisites change quickly: every claim links to its source with a date, so check the linked page before you present. The data is fictional: the click-through is illustrative and built from Microsoft's public sample data, and the optional live deployment deploys that same sample data into **your own** tenant, where it creates billable resources.

**See what Microsoft IQ is and how its four capabilities work together.** This pattern explains Microsoft IQ with diagrams first and prose second. It ships an offline, ten-step click-through that answers one business question with all four IQs, and one script that deploys the same story on Microsoft's public sample data in your own tenant. It is written for architects, technical leaders and anyone who has to explain how Work IQ, Fabric IQ, Foundry IQ and Web IQ fit together. The click-through needs no tenant, licence or network.

## Microsoft IQ in 60 seconds

Microsoft describes Microsoft IQ as "a unified intelligence layer for enterprise AI—one where every agent and Copilot interaction is grounded in a shared, continuously evolving understanding of the organization" ([Microsoft IQ documentation](https://learn.microsoft.com/en-us/microsoft-iq/)). At Ignite 2026 it was announced as an enterprise context management platform that brings the four IQs together with more than 350 third-party connectors ([announcement](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)).

| IQ | Gives an agent | Microsoft's description |
|---|---|---|
| <img src="./docs/assets/icons/m365-people.svg" width="24" alt=""/> **Work IQ** | Context on how people work | Provides "live understanding of how employees work, with context on people, collaboration, and workflows." |
| <img src="./docs/assets/icons/fabric.svg" width="24" alt=""/> **Fabric IQ** | The live state of the business | Provides "the live state of the business, so agents understand business entities and their relationships, properties, actions, and rules." |
| <img src="./docs/assets/icons/foundry-iq.svg" width="24" alt=""/> **Foundry IQ** | Curated institutional knowledge | Provides "curated institutional knowledge on the context of policies, authoritative documents, and reusable knowledge bases." |
| <img src="./docs/assets/icons/web-globe.svg" width="24" alt=""/> **Web IQ** | Fresh outside context | Provides AI systems and agents with "fresh, real-world intelligence from across the web." |

> [!NOTE]
> Count four IQs. The Foundry IQ concept page still says "three IQ workloads", but the hub, the Build and Ignite 2026 posts and the Fabric IQ page all list four.

## Pattern at a glance

[![Pattern at a glance](./docs/assets/microsoft-iq-showcase-architecture.png)](./docs/assets/microsoft-iq-showcase-architecture.png)

<sub>Editable source: [`docs/assets/microsoft-iq-showcase-architecture.drawio`](./docs/assets/microsoft-iq-showcase-architecture.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

## What's inside

[![Service catalog](./docs/assets/service-catalog.png)](./docs/assets/service-catalog.png)

<sub>Editable source: [`docs/assets/service-catalog.drawio`](./docs/assets/service-catalog.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

<table>
  <tr>
    <td align="center" width="25%"><img src="./docs/assets/icons/m365-people.svg" width="48" alt="Work IQ"><br><b>Work IQ</b><br><sub>How people work: mail, meetings, files, chats, people.</sub></td>
    <td align="center" width="25%"><img src="./docs/assets/icons/fabric.svg" width="48" alt="Fabric IQ"><br><b>Fabric IQ</b><br><sub>The live state of the business: entities, rules, actions.</sub></td>
    <td align="center" width="25%"><img src="./docs/assets/icons/foundry-iq.svg" width="48" alt="Foundry IQ"><br><b>Foundry IQ</b><br><sub>Policies and documents in knowledge bases, with citations.</sub></td>
    <td align="center" width="25%"><img src="./docs/assets/icons/web-globe.svg" width="48" alt="Web IQ"><br><b>Web IQ</b><br><sub>Ranked, citation-ready evidence from the web.</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="./docs/assets/icons/copilot.svg" width="48" alt="Microsoft 365 Copilot"><br><b>Microsoft 365 Copilot</b><br><sub>Copilot experiences that can use Work IQ and Fabric IQ.</sub></td>
    <td align="center"><img src="./docs/assets/icons/copilot-studio.svg" width="48" alt="Copilot Studio"><br><b>Copilot Studio</b><br><sub>Agents that add Work IQ, Fabric IQ and Foundry IQ as tools.</sub></td>
    <td align="center"><img src="./docs/assets/icons/foundry-agent-service.svg" width="48" alt="Foundry Agent Service"><br><b>Foundry Agent Service</b><br><sub>Agents that call a knowledge base and Work IQ.</sub></td>
    <td align="center"><img src="./docs/assets/icons/agent-365.svg" width="48" alt="Agent 365"><br><b>Agent 365</b><br><sub>The control plane for agents, kept apart from the IQs.</sub></td>
  </tr>
</table>

## The four IQs compared

| Criteria | Work IQ | Fabric IQ | Foundry IQ | Web IQ |
|---|---|---|---|---|
| Answers | How does work happen here? | What is the state of the business? | What does our organization know? | What is happening outside right now? |
| Knows | Mail, meetings, files, chats, people, business-app data | Entities, relationships, rules and metrics over live data | Policies, contracts, documents and federated sources | Web pages, news, images, video, places |
| Reach it via | MCP, A2A, REST, CLI | MCP for Power BI, Ontology MCP, data agents | Knowledge base REST or SDK, MCP | REST, MCP, SDK |
| Identity | Delegated user only | The requesting user; source security applies | Entra passthrough; ACLs configured | API key or Entra app; public content |
| Status | CLI ![GA](./docs/assets/badges/ga.svg); `retrieve` ![Preview](./docs/assets/badges/preview.svg) | MCP for Power BI ![GA](./docs/assets/badges/ga.svg); ontology ![Preview](./docs/assets/badges/preview.svg) | Mixed by API and feature | Core APIs ![GA](./docs/assets/badges/ga.svg); Commerce ![Private preview](./docs/assets/badges/private-preview.svg) |
| **Use when** | **The answer lives in mail, meetings, files or people** | **You need live business state and shared definitions** | **You need cited policy or document answers** | **You need fresh outside context** |

Status is quoted per access path on 2026-12-18; see [10 - Working together](./docs/10-working-together.md#where-each-iq-is-documented-to-work) for the full matrix.

## See it in action

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./docs/assets/icons/file.svg" width="28" alt=""/> | Open [`samples/click-through/index.html`](./samples/click-through/index.html) in Edge or Chrome. | ☐ The page shows "Step 1 of 10" |
| **2** | <img src="./docs/assets/icons/gear.svg" width="28" alt=""/> | Step with the arrow keys; press `N` for presenter notes. | ☐ Each step highlights one IQ |
| **3** | <img src="./docs/assets/icons/users.svg" width="28" alt=""/> | Present with the [script](./docs/11-demo-walkthrough.md): 10 minutes or 30. | ☐ You said "illustrative" at least once |

| The agent plans | Fabric IQ builds on live data | A grounded answer a person approves |
|---|---|---|
| [![Plan](./docs/assets/click-through-plan.png)](./docs/assets/click-through-plan.png) | [![Fabric IQ](./docs/assets/click-through-fabric.png)](./docs/assets/click-through-fabric.png) | [![Answer](./docs/assets/click-through-answer.png)](./docs/assets/click-through-answer.png) |

## Documentation map

All narrative documents live under `docs/`; this README is the only one at the root.

| | Doc | What you will learn | Time |
|---|---|---|---|
| <img src="./docs/assets/icons/copilot.svg" width="24" alt=""/> | [01 - Architecture](./docs/01-architecture.md) | What Microsoft IQ is, the reference architecture, trust boundaries, locked decisions | 10 min |
| <img src="./docs/assets/icons/subscription.svg" width="24" alt=""/> | [02 - Prerequisites](./docs/02-prerequisites.md) | What each IQ needs to run live, costs and regional limits | 8 min |
| <img src="./docs/assets/icons/file.svg" width="24" alt=""/> | [03 - Run the demo](./docs/03-run-the-demo.md) | Offline or live, step by step | 5 min |
| <img src="./docs/assets/icons/gear.svg" width="24" alt=""/> | [04 - Testing](./docs/04-testing.md) | Automated checks, the live results, and the checks that are yours | 6 min |
| <img src="./docs/assets/icons/alerts.svg" width="24" alt=""/> | [05 - Troubleshooting](./docs/05-troubleshooting.md) | Which part is silent, and why | 6 min |
| <img src="./docs/assets/icons/m365-people.svg" width="24" alt=""/> | [06 - Work IQ](./docs/06-work-iq.md) | Surfaces, identity, billing, Work IQ versus Graph | 8 min |
| <img src="./docs/assets/icons/fabric.svg" width="24" alt=""/> | [07 - Fabric IQ](./docs/07-fabric-iq.md) | Layers, ontology, agents, prerequisites | 8 min |
| <img src="./docs/assets/icons/foundry-iq.svg" width="24" alt=""/> | [08 - Foundry IQ](./docs/08-foundry-iq.md) | Knowledge bases, agentic retrieval, security | 8 min |
| <img src="./docs/assets/icons/web-globe.svg" width="24" alt=""/> | [09 - Web IQ](./docs/09-web-iq.md) | APIs, resource model, privacy limits | 7 min |
| <img src="./docs/assets/icons/toolbox.svg" width="24" alt=""/> | [10 - Working together](./docs/10-working-together.md) | The story, two composition patterns, the integration matrix | 12 min |
| <img src="./docs/assets/icons/users.svg" width="24" alt=""/> | [11 - Demo walkthrough](./docs/11-demo-walkthrough.md) | A presenter script and the questions you will get | 8 min |
| <img src="./docs/assets/icons/code.svg" width="24" alt=""/> | [12 - Configuration reference](./docs/12-configuration-reference.md) | Every value you can change | 5 min |
| <img src="./docs/assets/icons/dev-console.svg" width="24" alt=""/> | [13 - Live deployment](./docs/13-live-deployment.md) | Deploy Microsoft's sample data with one command, and what it returns | 12 min |
| <img src="./docs/assets/icons/gear.svg" width="24" alt=""/> | [13b - Manual deployment](./docs/13b-manual-deployment.md) | The same environment with plain commands and the portal | 10 min |

Suggested order for a first read: 01, 10, 11, then the IQ you care about most. Planning a live demo? Add 02, 13 and the Azure quick start below.

## Two ways to present

| Criteria | Offline click-through | Live on Microsoft's sample data |
|---|---|---|
| Needs | A browser | An Azure subscription where you are Owner, PowerShell 7, git, uv and azd, and for Fabric IQ a Fabric capacity |
| Risk | None | Previews, quota, tenant settings, billing |
| Proves | The concept | That the story's numbers come back from real services in your tenant |
| **Recommendation** | **Start here** | **One command after the concept lands; stop the billing when you finish** |

## Azure quick start

One script deploys Microsoft's two public IQ sample repositories, pinned to commits, into your own tenant: one Foundry project with `gpt-5.4` and `text-embedding-3-large`, one Azure AI Search service with two knowledge bases, and one Fabric workspace for a fictional retailer. It checks your tenant first, so a wrong sign-in stops it before anything is created. It is read-only until `Deploy`.

**Prerequisites:** PowerShell 7, git, [uv](https://docs.astral.sh/uv/) and the [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/install-azd) with the `azure.ai.agents` and `azure.ai.connections` extensions; an Azure subscription where you are Owner; quota for the two models; for Fabric IQ, a Fabric capacity or permission to create one. Details: [02](./docs/02-prerequisites.md#what-the-one-command-deployment-needs).

```powershell
# 1. Sign in with azd to YOUR demo tenant. Use the explicit tenant ID; never a bare login.
azd auth login --tenant-id <TENANT_ID>

# 2. Record the target. demo-ids.local.json is gitignored; set tenant.tenantId and tenant.subscriptionId.
Copy-Item demo-ids.template.json demo-ids.local.json
git check-ignore -v demo-ids.local.json

# 3. Read the plan (no network calls), then run the read-only preflight (no FAIL rows allowed).
./scripts/live/live-demo.ps1 -Action Plan
./scripts/live/live-demo.ps1 -Action Check

# 4. Deploy (about 30 to 50 minutes the first time; see docs/13) and test.
./scripts/live/live-demo.ps1 -Action Deploy
./scripts/live/live-demo.ps1 -Action Test

# 5. Stop the billing when you finish.
./scripts/live/live-demo.ps1 -Action Pause      # suspend the Fabric capacity
./scripts/live/live-demo.ps1 -Action Teardown   # or delete everything
```

| What you want | Set in `demo-ids.local.json` or pass |
|---|---|
| A different region or names | `deployment.location`, `deployment.environmentName` |
| A cheaper or bigger Search tier | `deployment.searchSku` (default `basic`) |
| Reuse a Fabric capacity you already have | `deployment.fabric` = `existing`, plus `fabricCapacityName` and `fabricCapacityResourceGroup` |
| No Fabric at all | `-SkipFabric` |
| Stop before provisioning, and fail the test, when the Fabric ontology or data agent is missing | `-RequireFabricIQ` on `Deploy` and `Test` |
| Find out whether your tenant lets Fabric create an ontology and a data agent | `-Action Check -ProbeFabricIQ` (it creates and deletes two throwaway items, so it needs the workspace a first `Deploy` creates) |

> [!NOTE]
> The deployment above covers Foundry IQ, the Fabric lakehouse data, the ontology and the data agent. The ontology needs a tenant setting that only a Fabric administrator can switch on; without it `Deploy` finishes with exit code 2 and names the setting, unless you pass `-RequireFabricIQ`, which stops it before anything is provisioned. One gap remains in Microsoft's sample: its data agent answers from its graph and semantic model but reports its ontology source as unavailable, so that check is a warning ([04](./docs/04-testing.md#the-data-agent-and-its-ontology-source)). **Work IQ** needs three emails that you send by hand, a Microsoft 365 Copilot licence and tenant consent, and **Web IQ** needs a key from its preview. Neither is automated; [13](./docs/13-live-deployment.md) explains how to add them. If you cannot run PowerShell or azd, [13b](./docs/13b-manual-deployment.md) shows the same steps with plain commands and the portal. This pattern ships no infrastructure of its own: it runs Microsoft's templates at the pinned commits in [`scripts/live/upstream.lock.json`](./scripts/live/upstream.lock.json).

## Live validation

The deployment above was run for real on 2026-12-21 in a demo tenant (`swedencentral`, Azure AI Search Basic, an existing Fabric F4 capacity) after a full teardown, and the smoke test was run against it with `-RequireFabricIQ`. Thirteen checks passed and none failed. One is a known gap in the sample's data agent, and two need things only your own tenant has. An earlier run on 2026-12-18 had the ontology tenant setting off, and the four ontology checks were blocked. [04 - Testing](./docs/04-testing.md#live-validation) lists every row and what was fixed along the way.

<a href="./docs/assets/evidence/live-validation.png"><img src="./docs/assets/evidence/live-validation.png" width="900" alt="Live validation result: 13 passed, 0 failed, 1 known gap, 2 not run"></a>

| IQ | Result on Microsoft's sample data |
|---|---|
| <img src="./docs/assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | ✅ Passed: the HR knowledge base answers a role question from the role library, and the NASA knowledge base answers with cited sources |
| <img src="./docs/assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ, lakehouse data | ✅ Passed: the hammer is at 30 available in Seattle and 106 in Tacoma, three stores do not stock it, and the suppliers' lead times are 12 and 3 days |
| <img src="./docs/assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ, ontology ![Preview](./docs/assets/badges/preview.svg) | ✅ Passed: the ontology endpoint returns the same stock numbers and lead times in natural language |
| <img src="./docs/assets/icons/fabric-data-agent.svg" width="20" alt=""/> Fabric IQ, data agent ![Preview](./docs/assets/badges/preview.svg) | ✅ Passed from its semantic model and review graph. ⚠️ Known gap: it reports its ontology source as unavailable |
| <img src="./docs/assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | ⏳ Not run: needs a Copilot licence, tenant consent and three seeded emails |
| <img src="./docs/assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | ⏳ Not run: needs a key from the preview ![Preview](./docs/assets/badges/preview.svg) |

## Customize the story

The click-through renders from one file, `samples/click-through/scenario.js`. Change the question, evidence and answer to retarget it to another domain without touching shared code; a guard test fails if example-domain words leak back in. See [12 - Configuration reference](./docs/12-configuration-reference.md).

> [!TIP]
> Retargeting is four edits: `question`, `plan`, `evidence` and `answer`. Then list the new domain's words in `guard.domainTerms` and run the tests.

## File index

| Path | Purpose |
|---|---|
| `docs/` | All narrative docs (01 to 13b), diagrams in `docs/assets/`, official icons in `docs/assets/icons/`, local status badges in `docs/assets/badges/`, live-run evidence in `docs/assets/evidence/` |
| `samples/click-through/` | The offline click-through: `index.html`, `scenario.js`, `engine.js`, `app.js`, `styles.css` |
| `scripts/` | Diagram export, doc lint and badge generation |
| `scripts/live/` | The live deployment: `live-demo.ps1`, `smoke_test.py`, `upstream.lock.json` (pinned commits) and `expectations.json` (the facts the live test expects) |
| `tests/` | Click-through, configuration, live-script, public-safety and doc-visual checks |
| `demo-ids.template.json` | Template for your tenant, deployment options and live identifiers; copy it to `demo-ids.local.json` |
| `.upstream/` | Created by the live script: Microsoft's two sample repositories at the pinned commits, with the settings they generate. Gitignored |
| `CHANGELOG.md` | Release notes, sources and corrections |

## Distribution

Commit the repository as it is. `.gitignore` excludes populated identifiers (`demo-ids.local.json` and `*.local.*`), secrets, the `.upstream/` folder with the sample's generated `.env` files, and local tool output, and `demo-ids.template.json` is the committed template. Never commit populated identifiers, tenant or subscription IDs, API keys or secrets; a test fails if a GUID that is not a public product constant appears in a doc or script. There is no pipeline, because a person deploys the live demo with their own identity; if you add continuous integration, run `uv run --with pytest pytest -q` and `python scripts/export_diagrams.py docs/assets --check`, and keep deployment out of it.

> [!IMPORTANT]
> Icons are Microsoft's official architecture icons, used as their terms allow; see [`docs/assets/icons/README.md`](./docs/assets/icons/README.md). Keep the product name next to each icon and do not crop, recolor or distort them.

## Decision provenance

| Artifact | What it records |
|---|---|
| [`CHANGELOG.md`](./CHANGELOG.md) | The v1.1.0 entry: what changed, how the live deployment was validated, sources checked, claims corrected and caveats |
| [`docs/01-architecture.md`](./docs/01-architecture.md#locked-decisions) | The locked decisions and their rationale |

---

*Last updated: 2026-12-21*
