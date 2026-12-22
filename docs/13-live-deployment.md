[README](../README.md) › [Documentation map](../README.md#documentation-map) › 13 Live deployment

# 13 - Live deployment: Microsoft's sample data in one command

<p>
<img src="./assets/icons/dev-console.svg" width="40" alt="Deployment script"/>&nbsp;
<img src="./assets/icons/foundry-project.svg" width="40" alt="Foundry project"/>&nbsp;
<img src="./assets/icons/ai-search.svg" width="40" alt="Azure AI Search"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/m365-mail.svg" width="40" alt="Work IQ seed emails"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/subscription.svg" width="40" alt="Azure subscription"/>
</p>

![One command](./assets/badges/one-command.svg) ![Microsoft sample data](./assets/badges/sample-data.svg) ![Optional](./assets/badges/optional.svg) ![Preview](./assets/badges/preview.svg)

The offline click-through tells the story with illustrative data. This page shows how to make the same story real: one PowerShell script deploys Microsoft's public IQ sample repositories into **your own** tenant, so the questions from the click-through are answered by live services. The data is a fictional home-improvement retailer: store inventory and suppliers in Microsoft Fabric, sample HR documents in Azure AI Search, and three seed emails for Work IQ. You need an Azure subscription where you are Owner and, for Fabric IQ, a Fabric capacity. The script checks your tenant before it changes anything, runs Microsoft's own templates at pinned commits, and ends with a smoke test. Facts were checked against the repositories and Microsoft Learn on 2026-12-18, and the deployment was run on that date; the results are in [04 - Testing](./04-testing.md#live-validation).

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | The command | `./scripts/live/live-demo.ps1 -Action Deploy`, after `-Action Check`. `Plan`, `Test`, `Pause`, `Resume` and `Teardown` complete the set |
| <img src="./assets/icons/storage.svg" width="24" alt=""/> | What you get | One Foundry project with two models, one Azure AI Search service with two knowledge bases, and one Fabric workspace with a lakehouse, a graph model, a semantic model and a report, plus an ontology when your tenant allows it |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Which tenant | The one in `demo-ids.local.json`. azd is the only identity the script uses, and a token for any other tenant is rejected |
| <img src="./assets/icons/cost-management.svg" width="24" alt=""/> | What it costs | Real money until you stop it: the Fabric capacity bills while it runs and Azure AI Search bills continuously. Prices are not quoted here; see [Cost, pause and clean up](#cost-pause-and-clean-up) |
| <img src="./assets/icons/policy.svg" width="24" alt=""/> | What is not automated | Work IQ (three emails you send by hand, a Copilot licence, tenant consent) and Web IQ (a key from the preview ![Preview](./assets/badges/preview.svg)) |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | No script? | [13b - Manual deployment](./13b-manual-deployment.md) runs the same steps with plain commands, and links the portal-only quickstarts |

## Phase 0: authenticate to the right tenant

Use a demo tenant that you own. The Azure Developer CLI (azd) keeps its own sign-in, separate from the Azure CLI by default, and both Microsoft samples authenticate through azd. So azd is the identity that decides where the resources land, and it must be signed in to the right tenant before anything else.

> [!NOTE]
> If you ever ran `azd config set auth.useAzCliAuth true` ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/use-terraform-for-azd)), azd borrows the Azure CLI's account instead. Then the Azure CLI must be signed in to the same tenant, or you can turn the setting off. `-Action Check` catches either case, because it compares the tenant claim of azd's token with your identifiers file.

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/entra-id.svg" width="28" alt=""/> | Find your demo tenant ID and subscription ID. If you do not know them, ask; never guess and never reuse another tenant. | ☐ You have both IDs |
| **2** | <img src="./assets/icons/gear.svg" width="28" alt=""/> | Sign in with azd for that tenant: `azd auth login --tenant-id <TENANT_ID>` | ☐ The browser sign-in finished with the account you expect |
| **3** | <img src="./assets/icons/folder.svg" width="28" alt=""/> | Copy `demo-ids.template.json` to `demo-ids.local.json` and set `tenant.tenantId` and `tenant.subscriptionId`. | ☐ `git check-ignore -v demo-ids.local.json` prints a rule |
| **4** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | Run `./scripts/live/live-demo.ps1 -Action Check`. | ☐ The `azd tenant` row says PASS and names the account you expect |

> [!IMPORTANT]
> The script never trusts ambient state. Every token it uses is requested for the tenant in your identifiers file, and its tenant claim is compared with that value before any request is made. The Azure CLI is not used, because its active account changes whenever you sign in elsewhere. If `Check` shows an informational row that the Azure CLI points at another tenant, that is expected and harmless.

## Fast path: one command

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/code.svg" width="28" alt=""/> | Read what will happen. This makes no network calls and masks every GUID. | ☐ The plan shows the tenant, subscription, region and Fabric option you intend |
| **2** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | Run the read-only preflight. Add `-ProbeFabricIQ` to learn whether your tenant lets Fabric create an ontology and a data agent. | ☐ No `FAIL` rows |
| **3** | <img src="./assets/icons/storage.svg" width="28" alt=""/> | Deploy. Leave it running; the Azure AI Search service alone takes several minutes. | ☐ "Deployed in N minutes" |
| **4** | <img src="./assets/icons/gear.svg" width="28" alt=""/> | Run the smoke test. | ☐ Foundry IQ, the Fabric data checks, the ontology and the data agent pass; Work IQ and Web IQ show as skipped |
| **5** | <img src="./assets/icons/m365-mail.svg" width="28" alt=""/> | Optional: seed the Work IQ mailbox and add a Web IQ key (below). | ☐ The three emails are in the test user's Inbox |
| **6** | <img src="./assets/icons/cost-management.svg" width="28" alt=""/> | When you finish, stop the billing. | ☐ The Fabric capacity is `Paused`, or everything is torn down |

```powershell
./scripts/live/live-demo.ps1 -Action Plan
./scripts/live/live-demo.ps1 -Action Check
./scripts/live/live-demo.ps1 -Action Deploy
./scripts/live/live-demo.ps1 -Action Test

./scripts/live/live-demo.ps1 -Action Pause      # stop Fabric billing between sessions
./scripts/live/live-demo.ps1 -Action Resume     # start it again before the next one
./scripts/live/live-demo.ps1 -Action Teardown   # delete everything
```

Every setting is optional except your tenant and subscription. The defaults deploy to `swedencentral` with Azure AI Search Basic and a new Fabric capacity; to reuse a capacity you already have, set `fabric` to `existing`. All options are in [12 - Configuration reference](./12-configuration-reference.md#live-deployment).

When the Fabric IQ items (the ontology and the data agent) are not optional for you, add `-RequireFabricIQ` to `Deploy` and `Test`. [Making sure the Fabric IQ items are in place](#making-sure-the-fabric-iq-items-are-in-place) says what it changes.

## How long it takes

Most of the time is spent waiting for services to be created, not working on your machine. These timings are from a deployment started from nothing on 2026-12-18 (`swedencentral`, an existing Fabric capacity, Azure AI Search Basic, no earlier checkout or azd environment). Yours will differ a little, and a busy region can be slower.

| | Stage | Measured | Why |
|---|---|---|---|
| <img src="./assets/icons/dev-console.svg" width="20" alt=""/> | Local setup: preflight, fetch, Python environment, azd environment, Fabric workspace | About 1.5 minutes | Two shallow clones at the pinned commits and a locked Python environment |
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> | Azure resources, first `azd provision` | About 14 minutes | Creating the Azure AI Search service alone took 9 minutes, the Foundry account 3 |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> | Fabric items | 7 to 11 minutes | The lakehouse loads its eleven tables one after another, about 16 seconds each; then the graph, the web analytics lakehouse, the semantic model and the report |
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> | Seeding the IQ Series sample | About 12 seconds | 194 documents into one index |
| <img src="./assets/icons/dev-console.svg" width="20" alt=""/> | **A first deployment, end to end** | **About 30 to 50 minutes** | The stages above. The 2026-12-18 run took 30 minutes with one automatic retry of the Fabric steps, because the pinned Fabric SDK failed right after creating the lakehouse. The 2026-12-21 run took 49 minutes with three passes: the same retry, then a third pass that finished the toolbox step once Foundry accepted it, about half an hour after the project was created |
| <img src="./assets/icons/dev-console.svg" width="20" alt=""/> | A re-run on an existing deployment | About 9 to 15 minutes | Azure has nothing to change; the Fabric pass and the seed run again. The 15-minute run included one 4.5-minute stall at the start of the seed |
| <img src="./assets/icons/gear.svg" width="20" alt=""/> | The smoke test | About 35 seconds without Fabric, about 3 minutes with it | The ontology and data agent answer in 10 to 40 seconds each. The 2026-12-18 run skipped the six checks that needed a missing prerequisite |

> [!TIP]
> Start `-Action Deploy` before you need to present, and keep the session open until it finishes. A re-run after a fix is much shorter than a first run, because the long-lived resources already exist.

## What the script does

[![One command, eight steps](./assets/live-deployment-flow.png)](./assets/live-deployment-flow.png)

<sub>Editable source: [`assets/live-deployment-flow.drawio`](./assets/live-deployment-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Step | What happens | Where it runs | Changes anything? |
|---|---|---|---|
| 1 Preflight | Checks tools, azd sign-in and tenant, subscription, roles, resource providers, model quota, the Fabric capacity and Work IQ readiness | Your machine | No |
| 2 Fetch | Clones `microsoft/iqdeepdive` and `microsoft/iq-series` at the commits in `upstream.lock.json` into `.upstream/` and verifies each commit | Your machine | Local files only |
| 3 Prepare Python | Runs `uv sync` in the Deep Dive checkout. If your uv package index differs from the one in the lock file, it re-locks against yours with the same versions | Your machine | Local files only |
| 4 Fabric capacity | With an existing capacity: resumes it if paused, then creates the workspace on it. With `create`, the template creates the capacity | Fabric | Yes |
| 5 azd environment | Creates or reuses the azd environment and sets the values in [12](./12-configuration-reference.md#azd-settings-the-script-applies) | Your machine | Local files only |
| 6 Provision | `azd provision`: the Bicep template, then Microsoft's post-provision scripts that create the knowledge bases, the toolbox and the Fabric items. The sample's hook carries on after a failed script, so the script reads the failures from its output, checks that every Fabric identifier exists, and retries up to four passes while a step can still make progress | Azure and Fabric | Yes |
| 7 Seed | Seeds the NASA knowledge base from the IQ Series sample into the same Search service, and writes the cookbook settings | Azure AI Search | Yes |
| 8 Record | Writes the endpoints and identifiers it learned back into `demo-ids.local.json` | Your machine | Local files only |

The script exits with `0` when everything is deployed, `1` when it stopped on an error, and `2` when the Azure side is deployed but a Fabric item is missing or a step of the sample's hook still failed. In that case it still seeds and records everything else, prints which identifiers or steps are affected and why, and tells you what to change before you re-run.

> [!NOTE]
> The script ships no infrastructure of its own. Microsoft's Bicep and scripts are the source of truth, so what you deploy is what Microsoft publishes at those commits. Pinning them means a later change upstream cannot break your next deployment. To move to newer revisions, change the commit in `upstream.lock.json`, deploy, run the test, and update `expectations.json` if the data changed.

## Making sure the Fabric IQ items are in place

<img src="./assets/icons/fabric.svg" width="40" alt="Microsoft Fabric"/>

Two Fabric IQ items depend on your tenant rather than on this script: the ontology ![Preview](./assets/badges/preview.svg) and the data agent ![Preview](./assets/badges/preview.svg) that is built over it. Microsoft's sample creates them in its last Fabric steps and carries on when one fails, so a tenant that refuses them used to be discovered only after a 30-minute deployment. The script now asks Fabric first, checks the result afterwards, and lets you decide whether a missing item is a warning or an error.

| Moment | Command | What it does | What you see |
|---|---|---|---|
| Before you deploy | `-Action Check -ProbeFabricIQ` | Creates a throwaway ontology and a throwaway data agent in the Fabric workspace, then deletes them | `PASS` when Fabric creates the item. `FAIL` when it refuses (`403 FeatureNotAvailable`), with the tenant setting to change. The workspace must exist, so the row says "no workspace yet" until a first `Deploy` has created it |
| Start of `Deploy`, existing capacity | `-Action Deploy` | Runs the same probe right after the workspace exists and before the long provisioning step | A refused item is a `WARN` and the deployment goes on |
| Start of `Deploy`, strict | `-Action Deploy -RequireFabricIQ` | The same probe | A refused item stops the run with exit code `1` before anything is provisioned |
| End of `Deploy` | either | Checks that every Fabric identifier the sample should have written is in its `.env` | Exit code `2` names the missing item |
| `Test` | `-Action Test -RequireFabricIQ` | Turns every skipped Fabric IQ check into a failure: a paused capacity, a missing ontology or a missing data agent | Exit code `1` and the reason on each row |

| | Ontology ![Preview](./assets/badges/preview.svg) | Data agent ![Preview](./assets/badges/preview.svg) |
|---|---|---|
| Tenant settings | **Users can create Fabric items** and **Users can create ontology (preview) items** ([Microsoft Learn](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview-tenant-settings)) | **Users can create Fabric items**. Answering questions also needs **Users can use Copilot and other features powered by Azure OpenAI** ([Microsoft Learn](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-tenant-settings)) |
| Capacity | Paid F2 or larger | Paid F2 or larger |
| Built from | The lakehouse tables | The ontology, the graph and the semantic model: the sample's script stops without an ontology |
| A change takes effect after | Up to 15 minutes | Up to one hour |
| Without the setting | Fabric answers `403 FeatureNotAvailable`, which it marks as not retriable. The lakehouse, its tables, the graph, the semantic model and the report are still created | The sample does not create it without an ontology. On 2026-12-21 a data agent could still be created by hand while the ontology could not |
| What to do | Ask a Fabric administrator, wait, then run `-Action Check -ProbeFabricIQ` until it passes, then re-run `-Action Deploy`, which continues from the items that exist | The same, then enable the Copilot setting before you ask the agent anything |

> [!IMPORTANT]
> **Redeploying after a teardown.** The sample records what it creates in its `.env`, and its scripts trust it. Identifiers of items in a deleted workspace would otherwise still be there and satisfy the completeness check. `Deploy` removes the Fabric item identifiers that belong to a different workspace before it provisions, and `Teardown` removes them after it deletes the workspace.

> [!NOTE]
> **Why the probe creates something.** Fabric documents no read-only way to ask whether a tenant setting is on. The admin API that lists tenant settings needs the `Tenant.Read.All` scope, which the Azure Developer CLI's token does not carry (it answers `403 InsufficientScopes`), and an empty create request is rejected as invalid input whether or not the feature is on. Reading `403 FeatureNotAvailable` as "the setting is off" is the likely meaning, not a documented one. Probe items use letters and digits only, because the ontology rejects a hyphen in its name with `400 InvalidInput`.

## What gets deployed

| | Resource | Purpose | Billing |
|---|---|---|---|
| <img src="./assets/icons/foundry-project.svg" width="20" alt=""/> | Foundry account and project | Hosts the models, the connections and the toolbox; the Deep Dive notebooks run against it | Models bill by use |
| <img src="./assets/icons/foundry-models.svg" width="20" alt=""/> | `gpt-5.4` and `text-embedding-3-large` deployments (Global Standard) | Chat and embeddings for the knowledge bases | Pay per token |
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> | Azure AI Search, Basic by default | Two sample indexes of HR and health documents, and the knowledge bases `contoso-company-kb-minimal` and `contoso-company-kb-low`; the NASA index and knowledge base from IQ Series | Continuous while it exists |
| <img src="./assets/icons/storage.svg" width="20" alt=""/> | Storage account | Used by the Foundry project | Small |
| <img src="./assets/icons/monitor.svg" width="20" alt=""/> | Log Analytics and Application Insights | Monitoring | Small |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> | Fabric workspace `ContosoDIYWorkspace` ![Preview](./assets/badges/preview.svg) | A lakehouse of the retailer's data, a product review graph, a web analytics lakehouse, a semantic model and a report; plus an ontology and a data agent when the tenant settings allow them | Fabric capacity while it runs |
| <img src="./assets/icons/entra-roles.svg" width="20" alt=""/> | Role assignments | Your user gets the Search, Foundry and project roles the notebooks need | None |

> [!WARNING]
> Microsoft's template also creates a Foundry toolbox and project connections for hosted agents. This pattern does not deploy the six hosted agents; each is an optional `azd deploy <agent>` in the Deep Dive sample.

> [!NOTE]
> **Naming.** Microsoft Learn and the pricing page now title Azure AI Search *Foundry IQ (Azure AI Search)* ([02](./02-prerequisites.md#foundry-iq)). This page says Azure AI Search for the resource, as the Azure resource type and the pinned template do.

## What the live data returns

The click-through story and the live data agree on purpose: the click-through numbers come from this sample data, and `expectations.json` asserts them. If you change either side, the test `test_live_expectations_match_the_click_through_story` and the live smoke test tell you.

| IQ | Ask | The sample returns | Checked by | Result, 2026-12-21 |
|---|---|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | "Which job roles are responsible for inventory strategy and budget oversight?" | The **Chief Operating Officer** role manages inventory and budgets, from the sample HR role library | `FOUNDRY-2` | ✅ Passed: the role-library passage for the Chief Operating Officer came back |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | A question about the NASA Earth at Night documents | Cited passages from the IQ Series knowledge base | `FOUNDRY-3` | ✅ Passed: the "Holiday Lights" page chunk came back with its citation |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ, lakehouse | The `inventory` rows for the Professional Claw Hammer (SKU HTHM001600) | Seattle 30 available (41 on hand, 11 reserved, reorder point 30), Tacoma 106, Everett 72, Spokane 48, Online 78; no row at all for Bellevue, Redmond and Kirkland | `FABRIC-LH-2` | ✅ Passed: exactly those numbers |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ, lakehouse | The suppliers of that SKU | Olympic Outdoor Goods (primary, 12 days, $13.16) and Harbor Home Products (3 days, $20.16) | `FABRIC-LH-3` | ✅ Passed: 12 and 3 days |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ, ontology ![Preview](./assets/badges/preview.svg) | The same two questions in natural language through the sample's `ask_ontology` tool | The same numbers, with the business meaning the ontology defines | `FABRIC-2` to `FABRIC-4` | ✅ Passed: Seattle 30, Tacoma 106, Everett 72 and Spokane 48; "No" for Bellevue; the two suppliers with 12 and 3 days. The endpoint also lists `list_ontology_entities` and `list_ontology_rules` |
| <img src="./assets/icons/fabric-data-agent.svg" width="20" alt=""/> Fabric IQ, data agent ![Preview](./assets/badges/preview.svg) | Total website revenue and conversion rate; the most mentioned review features; and the hammer stock question | Revenue 126,956.69 and conversion rate 12.25%; Battery life, Durability and Ease of use with 16 mentions each; and, for the stock question, the numbers the ontology returns | `FABRIC-AGENT-1` to `FABRIC-AGENT-3` | ✅ The first two passed. ⚠️ Known gap: for the stock question the agent said its ontology source was unavailable ([04](./04-testing.md#the-data-agent-and-its-ontology-source)) |
| <img src="./assets/icons/m365-mail.svg" width="20" alt=""/> Work IQ | "Check my recent emails for messages about the Professional Claw Hammer." | Three colleagues' emails, once you have seeded them | Not automated | ⏳ Not run: needs a Copilot licence, tenant consent and seeded mail |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | Any current question | Ranked results from the live web; they vary | Not automated | ⏳ Not run: needs a preview key |

> [!NOTE]
> **Last live run:** 2026-12-21, `swedencentral`, an existing Fabric F4 capacity, Azure AI Search Basic, sources pinned as in `upstream.lock.json`. Thirteen checks passed, none failed, one is a known gap (the data agent's ontology source) and two were not run. On 2026-12-18 the ontology checks were blocked by the tenant setting. The full matrix and the evidence are in [04 - Testing](./04-testing.md#live-validation).

> [!NOTE]
> The emails and the data disagree on purpose. The emails say Seattle is out of stock and that Bellevue and Redmond have units. The data says Seattle has 30 available, exactly at its reorder point, and that Bellevue and Redmond do not stock the hammer at all. Work IQ tells you what colleagues believe, and Fabric IQ tells you what the data shows. The sample mixes fictional names: the Fabric items are called Contoso DIY, the store names in the data and the emails say Zava Retail, and the HR documents say Contoso Electronics. The click-through uses Zava DIY throughout.

## Seed the Work IQ mailbox

Work IQ answers from a signed-in user's own Microsoft 365 data, so the sample is three emails that you place in a test user's mailbox. Neither the sample nor this script automates it: sending mail through Microsoft Graph would need an application with admin-consented `Mail.Send`, which the project does not create. The user also needs a Microsoft 365 Copilot licence, and a Global Administrator must have enabled Work IQ in the tenant. `-Action Check` reports both as information.

<details><summary><b>The three emails and how to send them</b></summary>

After a deployment the fixtures are on disk in `.upstream/iqdeepdive/data/workiq-fixtures/`. They are also public at the pinned commit.

| Fixture | What it says |
|---|---|
| [Urgent: Professional Claw Hammer out of stock at Seattle store](https://github.com/microsoft/iqdeepdive/blob/e38be1662259e5c564cfb202a91a44999c35f7df/data/workiq-fixtures/urgent-professional-claw-hammer-out-of-stock.txt) | An operations manager reports an empty shelf for three days and six complaints, and asks for a stock check and a store transfer |
| [RE: Weekly inventory report - Seattle flagged](https://github.com/microsoft/iqdeepdive/blob/e38be1662259e5c564cfb202a91a44999c35f7df/data/workiq-fixtures/weekly-inventory-report-seattle-flagged.txt) | An inventory analyst finds zero stock on several hand tools, says two other stores seem to have units and suggests checking two more for surplus |
| [Customer escalation - hammer unavailable again](https://github.com/microsoft/iqdeepdive/blob/e38be1662259e5c564cfb202a91a44999c35f7df/data/workiq-fixtures/customer-escalation-hammer-unavailable.txt) | A support lead reports the third escalation for the same product this week, from a contractor who needs five units by Friday |

1. Sign in to Outlook as the test user.
2. Send each fixture to that same user's address, using the subject and body of the fixture.
3. Outlook cannot impersonate the named colleague, so start each body with `Forwarded message from <name>, <role>`.
4. Check that all three messages are in the Inbox.

</details>

Then ask: "Check my recent emails for messages about the Professional Claw Hammer. Summarize what colleagues are saying and what actions have been requested." The sample's Work IQ agents and notebooks need the Work IQ switches described in the [IQ Deep Dive README](https://github.com/microsoft/iqdeepdive#enable-work-iq-retrieval-for-azure-ai-search); this script leaves them off.

## Run it live

After `Deploy`, the sample's notebooks run in the environment the script prepared, and the IQ Series cookbooks have their settings written.

| IQ | Where | What it shows |
|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | `.upstream/iqdeepdive/notebooks/foundryiq-basic.ipynb` and `foundryiq-mcp.ipynb` | Knowledge sources over the HR and health documents, and the knowledge base MCP endpoint. Try "What benefits are available, and when do I need to enroll?" |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | `.upstream/iq-series/Foundry-IQ/*/cookbook/` | The IQ Series cookbooks against the NASA knowledge base. Episode 2 also needs a Blob connection of your own |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | `fabriciq-ontology-mcp.ipynb`, `fabriciq-dataagent-mcp.ipynb` and `fabriciq-graph.ipynb` | The ontology and data agent endpoints, and graph queries |
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | `workiq-mcp.ipynb`, `workiq-a2a.ipynb` and `workiq-api-concepts.ipynb` | Work IQ over MCP and A2A, over the signed-in user's context |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | `foundryiq-webiq.ipynb`, which needs `WEB_IQ_KEY` | Web IQ as a knowledge source |
| <img src="./assets/icons/toolbox.svg" width="20" alt=""/> **Combined** | `foundryiq-fabriciq-ontology.ipynb` and `foundryiq-workiq.ipynb` | One Foundry IQ knowledge base that adds another IQ as a source: pattern B in [10](./10-working-together.md#pattern-b-one-foundry-iq-knowledge-base) |

Open a notebook in VS Code and choose the `.venv` inside `.upstream/iqdeepdive` as the kernel. Notebooks that call Fabric ask you to sign in in the browser, so use the same account as your azd sign-in.

## Cost, pause and clean up

| What | Bills when | How to stop it |
|---|---|---|
| Fabric capacity compute | While the capacity is running, whether or not you use it | `-Action Pause` suspends it; `-Action Resume` starts it again |
| OneLake storage | While the workspace's data exists, even when the capacity is paused ([OneLake consumption](https://learn.microsoft.com/en-us/fabric/onelake/onelake-consumption)) | `-Action Teardown` deletes the workspace |
| Azure AI Search | Continuously, from creation to deletion | `-Action Teardown` |
| Model deployments | Per token used | Idle deployments do not bill by themselves |
| Storage, monitoring | Small, continuous | `-Action Teardown` |

Pausing a capacity stops its compute billing, but any overage that has already accumulated is added to your Azure bill ([pause and resume](https://learn.microsoft.com/en-us/fabric/enterprise/pause-resume)). Check current prices before a long session: [Foundry IQ (Azure AI Search)](https://azure.microsoft.com/en-us/pricing/details/search/), [Microsoft Fabric](https://azure.microsoft.com/en-us/pricing/details/microsoft-fabric/), [Azure OpenAI](https://azure.microsoft.com/en-us/pricing/details/azure-openai/) and [Microsoft Foundry](https://azure.microsoft.com/en-us/pricing/details/microsoft-foundry/).

```powershell
./scripts/live/live-demo.ps1 -Action Pause
./scripts/live/live-demo.ps1 -Action Teardown   # asks you to type the environment name first; -Force skips that
```

You can run `-Action Test` straight after `-Action Resume`. For a short while after a capacity starts, Fabric lists only some of a lakehouse's tables, so the smoke test waits up to three minutes for the full list before it judges them.

> [!CAUTION]
> `Teardown` deletes the resource group and purges the soft-deleted Foundry account, so the names can be reused. It also deletes the Fabric workspace named `ContosoDIYWorkspace`, and only that one. With an existing capacity it then suspends the capacity. It does not touch a Work IQ app registration, because this script never creates one; if you enabled the sample's Work IQ switches yourself, remove that app in Microsoft Entra.

## Caveats

> [!IMPORTANT]
> Several lanes are previews, and the samples change often. The Fabric ontology, graph and data agent are ![Preview](./assets/badges/preview.svg). The commits are pinned for that reason, and the date of the last live run is in [04](./04-testing.md#live-validation).

> [!WARNING]
> The Fabric retail data is downloaded from a Microsoft GitHub repository's `main` branch while the Fabric step runs, so the numbers could change if that repository changes. The smoke test would then fail with a clear message, and you would update `expectations.json` and the click-through together.

> [!NOTE]
> On a redeploy after `-Action Teardown`, the sample's toolbox step answers `404` (`Project not found`, then `Subdomain does not map to a resource`) until about half an hour after the project was created. `Deploy` retries it with the other steps. In the second clean-room redeploy the last pass cleared it and the run ended with exit code `0`; in the first one it was still failing, `Deploy` exited with code `2` and named the step, and a later re-run set the toolbox's default version. Only hosted agents use that toolbox, and this pattern does not deploy them, so the demo is unaffected. A first deployment did not hit it. Details are in [05](./05-troubleshooting.md#live-deployment).

> [!NOTE]
> Both repositories are MIT licensed. The IQ Deep Dive `ATTRIBUTION.md` says some documentation and notebook content comes from another Microsoft repository under CC BY-SA 4.0. Read it before you reuse that content. Troubleshooting for this page is in [05](./05-troubleshooting.md#live-deployment).

---

Next: [13b - Manual deployment](./13b-manual-deployment.md) →

*Last updated: 2026-12-21*
