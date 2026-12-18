[README](../README.md) › [Documentation map](../README.md#documentation-map) › 13 Live demo data

# 13 - Live demo with Microsoft's sample data

<p>
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/m365-mail.svg" width="40" alt="Work IQ seed emails"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/storage.svg" width="40" alt="Sample data"/>&nbsp;
<img src="./assets/icons/subscription.svg" width="40" alt="Azure subscription"/>
</p>

![Optional](./assets/badges/optional.svg) ![Static only](./assets/badges/static-only.svg) ![Synthetic](./assets/badges/synthetic.svg)

This pattern ships no data to deploy: its [click-through](../samples/click-through/index.html) is synthetic and offline. For a live demo, Microsoft publishes sample data, deployment templates and notebooks in public repositories. This page maps them to the four IQs, lists what each one deploys and what stays manual, and gives the order to run things. Facts were read from the repositories and Microsoft Learn on 2026-12-18. Nothing on this page was deployed or run, and the repositories change often, so test a deployment before a live session.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/storage.svg" width="24" alt=""/> | Is there sample data? | Yes. Microsoft publishes sample data for Foundry IQ, Fabric IQ and Work IQ, and Web IQ answers from the live web. The Work IQ sample is three emails that you send by hand. |
| <img src="./assets/icons/code.svg" width="24" alt=""/> | Where is it? | The public [IQ Deep Dive](https://github.com/microsoft/iqdeepdive) and [IQ Series](https://github.com/microsoft/iq-series) repositories, plus two Microsoft Learn tutorials. |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | Is deployment documented? | Yes, in those repositories: `azd` for IQ Deep Dive, and a Deploy to Azure button or scripts for IQ Series. This page summarizes the steps and adds the checks that come first. |
| <img src="./assets/icons/cost-management.svg" width="24" alt=""/> | What does it cost? | Deployed resources are billable. Prices are not quoted here because they change; use each product's pricing page. |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Which tenant? | The one you intend. Verify the Azure CLI and `azd` accounts before every provisioning command. |

## Which source for which IQ

[![Live demo data map](./assets/live-demo-data-map.png)](./assets/live-demo-data-map.png)

<sub>Editable source: [`live-demo-data-map.drawio`](./assets/live-demo-data-map.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Option | Covers | How you deploy it | Choose it when |
|---|---|---|---|
| <img src="./assets/icons/code.svg" width="20" alt=""/> [IQ Deep Dive](https://github.com/microsoft/iqdeepdive) | Foundry IQ, Fabric IQ, Work IQ and Web IQ | `azd` with opt-in flags for Fabric IQ and Work IQ | You want one environment with all four IQs, notebooks and hosted agents. The IQ Series README describes it as "a three-day workshop concept". |
| <img src="./assets/icons/code.svg" width="20" alt=""/> [IQ Series](https://github.com/microsoft/iq-series) | Foundry IQ, Work IQ and Web IQ episodes; Fabric IQ episodes are marked "coming soon" | A Deploy to Azure button, or `deploy.ps1` and `deploy.sh`; the sample data is seeded automatically | You want the quickest Foundry IQ knowledge base, or guided episodes and cookbooks. |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> [Ontology tutorial](https://learn.microsoft.com/en-us/fabric/iq/ontology/tutorial-0-introduction) ![Preview](./assets/badges/preview.svg) | Fabric IQ | Follow the tutorial in a Fabric workspace, with sample data from [microsoft/fabric-samples](https://github.com/microsoft/fabric-samples/tree/main/docs-samples/iq/ontology/new-experience) | You want one small Fabric IQ segment about a fictional retailer. |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> [Foundry IQ portal quickstart](https://learn.microsoft.com/en-us/azure/search/get-started-portal-agentic-retrieval) | Foundry IQ | The Azure portal, with sample JSON documents from NASA's Earth at Night e-book | You want one small Foundry IQ segment. |

## What the sample data is

| IQ | Sample data | How it gets there |
|---|---|---|
| <img src="./assets/icons/m365-mail.svg" width="20" alt=""/> **Work IQ** | Three emails about one out-of-stock product, a hammer, at a Seattle store, from an operations manager, an inventory analyst and a support lead | Fixtures in IQ Deep Dive that you send to a test user by hand |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | A fictional DIY retailer: an ontology of products, categories, suppliers, stores and inventory, a product review graph and a web analytics semantic model | Scripts download the retailer's sample data from a Microsoft GitHub repository while provisioning and load it into a lakehouse |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | HR and health-benefits documents (an employee handbook, perks, a role library and plan details) and a short cloud architecture note; IQ Series uses NASA's Earth at Night documents | Scripts restore the pre-exported index data; IQ Series seeds its index automatically |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | None to deploy: results come from the live web | A Web IQ resource, an AppID and an API key ([09](./09-web-iq.md)) |

> [!NOTE]
> Names differ inside the sample. The Fabric items are called Contoso DIY, the seed emails name the retailer Zava Retail, and the documents use Contoso Electronics and Northwind. All are fictional. The review sentiment in the Fabric graph is deterministic fixture data generated during provisioning, not AI output.

## Before you deploy

| | Requirement | Where it is stated |
|---|---|---|
| <img src="./assets/icons/subscription.svg" width="24" alt=""/> | An Azure subscription with permission to create resources and role assignments | IQ Deep Dive README |
| <img src="./assets/icons/foundry-models.svg" width="24" alt=""/> | Quota in one region for `gpt-5.4` and `text-embedding-3-large` | IQ Deep Dive README |
| <img src="./assets/icons/code.svg" width="24" alt=""/> | Python 3.12 or later, `uv`, the Azure Developer CLI with the `azure.ai.agents` and `azure.ai.connections` extensions, and Git; GitHub Codespaces and Dev Containers also work | IQ Deep Dive README |
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | Fabric IQ: a Fabric-capable tenant, a Fabric or Power BI licence or an active trial, and permission to create an F2 capacity. The ontology items are ![Preview](./assets/badges/preview.svg) | IQ Deep Dive README, [07 - Fabric IQ](./07-fabric-iq.md) |
| <img src="./assets/icons/m365-people.svg" width="24" alt=""/> | Work IQ: access for each caller, a tenant enabled for Work IQ, and a Global Administrator for the one-time Entra app registration and admin consent. The direct notebooks and agents need a Microsoft 365 Copilot licence, Work IQ through Azure AI Search needs a Copilot credits plan, and the hosted Foundry IQ Work IQ agent needs a Copilot licence rather than credits | IQ Deep Dive README |
| <img src="./assets/icons/web-globe.svg" width="24" alt=""/> | Web IQ: the IQ Deep Dive README expects "access to the private preview" with an assigned `WEB_IQ_KEY`; the IQ Series guide describes a paid subscription, a Web IQ resource and an AppID | Both READMEs, [09 - Web IQ](./09-web-iq.md) |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | IQ Series only: Azure CLI, Python 3.10 or later and the `Microsoft.App` resource provider registered for automatic seeding | IQ Series infra README |

> [!WARNING]
> Provisioning creates billable resources and runs scripts that call Microsoft Fabric and Microsoft Entra. The Work IQ steps create an app registration and grant tenant-wide admin consent. Use a non-production tenant and subscription, read the README section for each flag before you enable it, and clean up when you finish.

## Deploy IQ Deep Dive

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/entra-id.svg" width="28" alt=""/> | Check the active Azure account, then sign in to `azd` for the same tenant. | ☐ The tenant and subscription are the ones you intend |
| **2** | <img src="./assets/icons/code.svg" width="28" alt=""/> | Clone the repository and install its dependencies. | ☐ `uv sync` finishes without errors |
| **3** | <img src="./assets/icons/subscription.svg" width="28" alt=""/> | Create an `azd` environment. It prompts for a name, a subscription and a location. | ☐ `azd env get-values` shows your subscription and location |
| **4** | <img src="./assets/icons/gear.svg" width="28" alt=""/> | Switch on only the optional services you can support. Every one is off by default. | ☐ You read the README section for each flag you set |
| **5** | <img src="./assets/icons/storage.svg" width="28" alt=""/> | Provision. This deploys the resources, seeds Search and, if enabled, creates the Fabric items. | ☐ A local `.env` file appears with the generated settings |
| **6** | <img src="./assets/icons/m365-mail.svg" width="28" alt=""/> | Seed the Work IQ mailbox by hand ([next section](#seed-the-work-iq-mailbox)). | ☐ The three emails are in the test user's Inbox |
| **7** | <img src="./assets/icons/file.svg" width="28" alt=""/> | Open a notebook from the `notebooks/` folder, select the `.venv` environment as the kernel and run it. | ☐ The notebook returns an answer from your own data |

```powershell
az account show --query "{tenant:tenantId, subscription:id, user:user.name}" -o table
azd auth login --tenant-id <TENANT_ID>

git clone https://github.com/microsoft/iqdeepdive
cd iqdeepdive
uv sync

azd env new
azd env get-values

# Optional services, all off by default
azd env set ENABLE_FABRIC_CAPACITY true      # creates an F2 Fabric capacity
azd env set ENABLE_FABRIC_ITEMS true         # lakehouse, ontology, graph, semantic model, data agent
azd env set ENABLE_WORK_IQ_KB_TOOLBOX true   # Work IQ knowledge base and toolbox
azd env set ENABLE_WORK_IQ true              # Work IQ agent; a Global Administrator is needed the first time

azd provision
```

- With no flags set, the deployment creates the Foundry project, the models, Azure AI Search and storage, monitoring, and the Foundry IQ knowledge bases over the HR and health documents.
- `ENABLE_FABRIC_ITEMS` needs a capacity or a workspace. Set `ENABLE_FABRIC_CAPACITY` to create a capacity, or set `FABRIC_WORKSPACE_ID` to use a workspace you manage.
- The Work IQ flags have their own prerequisites in the README: a Global Administrator enables Work IQ in the tenant, and the first run creates an Entra app registration.
- The hosted agents are optional. Deploy one with `azd deploy <agent>` after provisioning.

## Seed the Work IQ mailbox

Work IQ answers from a signed-in user's own Microsoft 365 data, so the sample is three emails that you place in a test user's mailbox. The repository does not automate this: seeding through Microsoft Graph would need an application with the admin-consented `Mail.Send` permission, which the project does not grant.

<details><summary><b>The three emails and how to send them</b></summary>

| Fixture | What it says |
|---|---|
| [Urgent: Professional Claw Hammer out of stock at Seattle store](https://github.com/microsoft/iqdeepdive/blob/main/data/workiq-fixtures/urgent-professional-claw-hammer-out-of-stock.txt) | An operations manager reports an empty shelf for three days and six complaints, and asks for a stock check and a store transfer |
| [RE: Weekly inventory report - Seattle flagged](https://github.com/microsoft/iqdeepdive/blob/main/data/workiq-fixtures/weekly-inventory-report-seattle-flagged.txt) | An inventory analyst finds zero stock on several hand tools, says two other stores seem to have units and suggests checking two more for surplus |
| [Customer escalation - hammer unavailable again](https://github.com/microsoft/iqdeepdive/blob/main/data/workiq-fixtures/customer-escalation-hammer-unavailable.txt) | A support lead reports the third escalation for the same product this week, from a contractor who needs five units by Friday |

1. Sign in to Outlook as the test user.
2. Send each fixture to that same user's address, using the subject and body of the fixture.
3. Outlook cannot impersonate the named colleague, so start each body with `Forwarded message from <name>, <role>`.
4. Check that all three messages are in the Inbox.

</details>

Then ask: "Check my recent emails for messages about the Professional Claw Hammer. Summarize what colleagues are saying and what actions have been requested." The fixtures seed email only. The README also shows a Teams chat prompt for one agent, and that one needs real chats.

## Run it live

| IQ | What to run | What it shows |
|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | `foundryiq-basic.ipynb` and `foundryiq-mcp.ipynb` | Indexed knowledge sources over the HR and health documents, and the knowledge base MCP endpoint. Try "What benefits are available, and when do I need to enroll?" |
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | `workiq-mcp.ipynb`, `workiq-a2a.ipynb` and `workiq-api-concepts.ipynb` | Work IQ as MCP tools, over A2A, and its API concepts, over the signed-in user's context. Try the Claw Hammer question above |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | `fabriciq-ontology-mcp.ipynb`, `fabriciq-dataagent-mcp.ipynb` and `fabriciq-graph.ipynb` | The ontology and data agent endpoints, and graph queries |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | `foundryiq-webiq.ipynb`, which needs `WEB_IQ_KEY` | Web IQ as an MCP server knowledge source that grounds a knowledge base in the web |
| <img src="./assets/icons/toolbox.svg" width="20" alt=""/> **Combined** | `foundryiq-workiq.ipynb`, `foundryiq-fabriciq-ontology.ipynb` and `foundryiq-fabriciq-dataagent.ipynb` | One Foundry IQ knowledge base that adds another IQ as a source: pattern B in [10 - Working together](./10-working-together.md#pattern-b-one-foundry-iq-knowledge-base) |

To run the same Work IQ question through a hosted agent, deploy the Work IQ knowledge-base agent and invoke it:

```powershell
azd deploy agent-toolbox-foundryiq-workiq
azd ai agent invoke agent-toolbox-foundryiq-workiq --new-session --new-conversation "Search my recent emails for Professional Claw Hammer and summarize requested actions. Use the knowledge base and its Work IQ source."
```

## Deploy IQ Series for a quick Foundry IQ demo

```powershell
az login --tenant <TENANT_ID>
az account set --subscription <SUBSCRIPTION_ID>

git clone https://github.com/microsoft/iq-series
cd iq-series\infra
.\deploy.ps1 -ResourceGroupName "iq-series-rg" -Location "eastus"
```

The infra README estimates 10 to 20 minutes, including automatic seeding. It creates an `earth-at-night` index with NASA's sample documents, an `earth-knowledge-source` and an `earth-knowledge-base`. The Deploy to Azure button in that README does the same from the portal.

| Resource | Purpose |
|---|---|
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> Azure AI Search (Standard) | Vector search, semantic ranking and agentic retrieval |
| <img src="./assets/icons/foundry-models.svg" width="20" alt=""/> Azure OpenAI deployments | `text-embedding-3-large` and a chat model; the README's default is `gpt-5.4-mini` |
| <img src="./assets/icons/foundry-project.svg" width="20" alt=""/> Foundry project and Search connection | Where the cookbooks run |
| <img src="./assets/icons/entra-roles.svg" width="20" alt=""/> Role assignments | Permissions for your user and service-to-service access |
| <img src="./assets/icons/gear.svg" width="20" alt=""/> Container Apps seeding runner | Seeds the index, the knowledge source and the knowledge base, then scales to zero |

## Connect the live data to the story

| Click-through lane | Synthetic example in the click-through | Live equivalent in the sample |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | A carrier slip email, a weekly review and a tracker | Three seeded emails about an out-of-stock product |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ | Orders at risk, shipments and region exposure, with a rule and an action | Products, stores and inventory in the ontology, reviews in the graph, traffic in the semantic model |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | Expedite approval, a carrier agreement and a service-credit policy | HR and health documents, a different subject, so ask about benefits |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | A port congestion report and a storm warning | Any current question; results vary |

> [!TIP]
> The two stories differ. Use the click-through for the concept, then switch to the live sample and say that you did. If you want one continuous story, retarget the click-through to the sample's retail scenario by editing `scenario.js` ([12](./12-configuration-reference.md)), and copy the facts from your own deployed environment rather than from the repositories, so the offline and live numbers agree.

## Clean up

```powershell
azd down                                              # IQ Deep Dive, from the repository folder
az group delete --name iq-series-rg --yes --no-wait   # IQ Series
```

> [!WARNING]
> The IQ Deep Dive README documents `azd down` for the Azure resources. It does not say what happens to the Fabric workspace and its items or to the Entra app registration that the scripts create, so check both after cleanup.

## Caveats

> [!IMPORTANT]
> Nothing on this page was deployed or run. The steps come from the repositories' documentation as read on 2026-12-18, and IQ Series was updated the same day. Test a deployment before a customer-facing session, and note which commit you used.

> [!CAUTION]
> Web IQ access wording differs across sources. The IQ Deep Dive README describes a private preview with an assigned key. The IQ Series guide says passage-only access is publicly available. The Web IQ [FAQ](https://learn.microsoft.com/en-us/web-iq/resources/faq) says passages work for every application while full-document formats need full document access. Confirm what your subscription can do before you promise a live Web IQ segment ([09](./09-web-iq.md)).

> [!NOTE]
> Code in both repositories is MIT licensed. The IQ Deep Dive attribution file says some documentation and notebook content comes from another Microsoft repository under CC BY-SA 4.0. Read its `ATTRIBUTION.md` before you reuse content in your own materials.

---

Next: [README](../README.md) →

*Last updated: 2026-12-18*
