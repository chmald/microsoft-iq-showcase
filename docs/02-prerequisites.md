[README](../README.md) › [Documentation map](../README.md#documentation-map) › 02 Prerequisites

# 02 - Prerequisites: what you need to run each IQ live

<p>
<img src="./assets/icons/subscription.svg" width="40" alt="Azure subscription"/>&nbsp;
<img src="./assets/icons/entra-id.svg" width="40" alt="Microsoft Entra ID"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Microsoft Fabric"/>&nbsp;
<img src="./assets/icons/ai-search.svg" width="40" alt="Azure AI Search"/>&nbsp;
<img src="./assets/icons/foundry-project.svg" width="40" alt="Foundry project"/>&nbsp;
<img src="./assets/icons/cost-management.svg" width="40" alt="Billing"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>
</p>

![Offline](./assets/badges/offline.svg) ![Preview](./assets/badges/preview.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

The offline click-through needs a browser and nothing else. Live segments, where you show a real IQ in your own tenant, need licences, capacity, roles and sometimes a paid Azure subscription. This page lists what each IQ requires, what it costs in qualitative terms, where regional and cloud limits apply, what the one-command deployment of Microsoft's sample data needs on your machine and in your subscription, and a pre-flight checklist. Requirements were read from Microsoft Learn on 2026-12-18; they change, so each row links its source.

## At a glance

| | Path | What you need |
|---|---|---|
| <img src="./assets/icons/file.svg" width="24" alt=""/> | Offline click-through | A browser. No tenant, no network, no licences |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | Deploy Microsoft's sample data ([13](./13-live-deployment.md)) | PowerShell 7, git, uv and the Azure Developer CLI; an Azure subscription where you are Owner; model quota; for Fabric IQ a Fabric capacity |
| <img src="./assets/icons/m365-people.svg" width="24" alt=""/> | Work IQ live | A Microsoft 365 tenant, a delegated sign-in through a Work IQ app you create, admin consent, and usage-based billing (or a Copilot licence) |
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | Fabric IQ live | A paid Fabric capacity (F2 or higher) for ontologies and data agents, tenant settings, Read and Build on the semantic model |
| <img src="./assets/icons/foundry-iq.svg" width="24" alt=""/> | Foundry IQ live | An Azure subscription and an Azure AI Search service; a Microsoft Foundry project and a model deployment when you connect agents or want model-assisted retrieval |
| <img src="./assets/icons/web-globe.svg" width="24" alt=""/> | Web IQ live | A paid Azure subscription (credits do not work) that Web IQ is enabled for, a Web IQ account and an API key from the Web IQ Developer Portal |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | The live app, all four IQs ([14](./14-live-app.md)) | The deployment above, plus the Work IQ and Web IQ rows of this table. The app starts with only Foundry IQ and Fabric IQ ready and tells you what the other two still need |

> [!TIP]
> Rehearse offline first. The click-through shows every step of the story with illustrative data, so you can decide which IQs are worth the effort of a live segment.

> [!NOTE]
> Do not collect these by hand. `./scripts/live/live-demo.ps1 -Action Check` is a read-only preflight that tests your tools, your sign-in, your subscription roles, resource providers, model quota and Fabric capacity in one pass, and reports Work IQ and Web IQ readiness (the Work IQ app and sign-in, the Web IQ provider, account and key) as information. [13 - Live deployment](./13-live-deployment.md) explains the rows.

## Prerequisites map

[![Prerequisites map](./assets/prerequisites-map.png)](./assets/prerequisites-map.png)

<sub>Editable source: [`assets/prerequisites-map.drawio`](./assets/prerequisites-map.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

## What the one-command deployment needs

These apply only if you run `live-demo.ps1`. The script checks every row, so treat this table as the explanation of what its `Check` output means.

| | Requirement | Why | How the script checks it |
|---|---|---|---|
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | PowerShell 7 or later, git, and uv | The script is PowerShell 7; git fetches the pinned sample commits; uv installs the samples' locked Python environments | `Tools` rows |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | The Azure Developer CLI (azd) with the `azure.ai.agents` and `azure.ai.connections` extensions | Microsoft's template declares hosted agents, and azd cannot load the project without the extension that owns that host type | `Tools` rows, with the install command as the fix |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | azd signed in to the **target tenant** | azd is the only identity the script uses. It requests every token for your tenant and rejects a token whose tenant claim differs. The Azure CLI is not used, because its active account drifts between tenants | `Identity` rows |
| <img src="./assets/icons/subscription.svg" width="24" alt=""/> | An enabled subscription in that tenant where you are **Owner**, or Contributor plus User Access Administrator | The template assigns roles to you on Search and Foundry, so it needs permission to create role assignments | `Subscription` rows |
| <img src="./assets/icons/foundry-models.svg" width="24" alt=""/> | Quota for `gpt-5.4` (50) and `text-embedding-3-large` (30), Global Standard, in the region you choose | The template deploys both with those capacities | `Quota` rows read your free quota |
| <img src="./assets/icons/resource-group.svg" width="24" alt=""/> | The resource providers `Microsoft.CognitiveServices`, `Microsoft.Search`, `Microsoft.Storage`, `Microsoft.OperationalInsights`, `Microsoft.Insights` and, for Fabric, `Microsoft.Fabric` | Azure registers a provider on first use if your role allows it, but a policy can block that | `Providers` rows |
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | Fabric IQ only: a Fabric or Power BI licence, Fabric APIs enabled for your account, and either permission to create an F2 capacity or an existing capacity you administer | The sample creates a workspace on the capacity and loads a lakehouse | `Fabric` rows |
| <img src="./assets/icons/m365-people.svg" width="24" alt=""/> | Work IQ only: the Work IQ Microsoft Entra app (a Global Administrator or Cloud Application Administrator creates it), a billing path (usage-based billing in the Microsoft 365 admin center, or a Microsoft 365 Copilot licence), your own sign-in through that app, and the three seed emails in your mailbox | Work IQ answers only as a signed-in user, from that user's own data, and it is billed per use. The azd identity cannot call it | `Work IQ (optional)` rows are information only. `-Action WorkIqSetup` and `-Action SignIn` do the parts a script can; the billing path and the emails are yours |
| <img src="./assets/icons/web-globe.svg" width="24" alt=""/> | Web IQ only: a paid Azure subscription that Web IQ is enabled for, a Web IQ account in the resource group, and an API key from the Web IQ Developer Portal ![Preview](./assets/badges/preview.svg) | Web IQ answers from the live web and is billed per call | `Web IQ (optional)` rows are information only. `-Action WebIqSetup` creates the account and `-Action WebIqKey` saves the key; the portal steps are yours |

> [!IMPORTANT]
> Check the tenant, not just the subscription. A subscription can be visible to more than one account, and the Azure CLI keeps one ambient account that changes whenever you sign in elsewhere. `Check` fails when azd's tenant differs from the tenant in your identifiers file, before it changes anything.

## Requirements per IQ

### Work IQ

| Requirement | Why | Source |
|---|---|---|
| A Microsoft 365 tenant and users | Work IQ grounds on that user's mail, meetings, files and chats | [Overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/) |
| Delegated Entra sign-in | Application-only access is not supported; on-behalf-of is | [API overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/api-overview) |
| Admin enablement and consent | Required before agents can call the APIs | [Permissions](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/permissions) |
| Usage-based billing and a spending policy | `retrieve` needs Copilot Credits and a policy that covers the caller | [Retrieve](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/mcp/retrieve) |
| Microsoft Copilot harness agent | Needed to add Work IQ in Copilot Studio | [Copilot Studio guide](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-work-iq) |

### Fabric IQ

| Requirement | Why | Source |
|---|---|---|
| Paid capacity F2 or higher (or P1 and above) | Ontology MCP and data agents; trial capacity is not supported for operations agents | [Data agents](https://learn.microsoft.com/en-us/fabric/data-science/concept-data-agent), [operations agents](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/operations-agent) |
| Tenant settings | "Users can create Fabric items" and "Users can create ontology (preview) items" ![Preview](./assets/badges/preview.svg). With the ontology setting off, the live run on 2026-12-18 got `403 FeatureNotAvailable` when it created the ontology. After the setting was on, the run on 2026-12-21 created it. `-Action Check -ProbeFabricIQ` tells you which case you are in before you deploy | [Ontology settings](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview-tenant-settings) |
| Read and Build on the semantic model | Needed to generate and query an ontology from a semantic model | [Generate from semantic models](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-generate-from-semantic-models) |
| Copilot and Azure OpenAI switches | Data agents; cross-geo settings outside the US or EU boundary | [Data agent settings](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-tenant-settings) |
| Nothing extra for Fabric IQ MCP over Power BI | Reports and models need not be on Fabric or Premium capacity | [Fabric IQ MCP](https://learn.microsoft.com/en-us/fabric/iq/connectors/fabric-iq-mcp) |

### Foundry IQ

| Requirement | Why | Source |
|---|---|---|
| An Azure subscription | The Azure AI Search service is an Azure resource | [Concept page](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq) |
| A Microsoft Foundry project | Needed to connect a Foundry agent to the knowledge base | [Agent connection guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect) |
| An Azure AI Search service in a supported region | The service hosts knowledge bases and sources | [Region support](https://learn.microsoft.com/en-us/azure/search/search-region-support) |
| A model deployment (optional) | Model-assisted planning and synthesis, and an embedding model for vectorization; a knowledge base can be created model-free | [Create a knowledge base](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-create-knowledge-base) |
| Roles | Search Service Contributor to create; Search Index Data Reader to retrieve | [Retrieve](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-retrieve) |
| Basic tier or higher for managed-identity model access | The Free tier can still run retrieval in supported regions | [Create an index](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-create-index) |

> [!NOTE]
> **Naming.** Microsoft Learn and the pricing page now title this service *Foundry IQ (Azure AI Search)*. The Azure resource type (`Microsoft.Search/searchServices`) and Microsoft's sample repositories still say Azure AI Search. This pattern says **Azure AI Search** for the Azure resource you create and pay for, and **Foundry IQ** for the knowledge-base capability on it: knowledge sources, knowledge bases and agentic retrieval.

### Web IQ

| Requirement | Why | Source |
|---|---|---|
| A paid Azure subscription | "Azure credits don't work for Web IQ" | [Overview](https://learn.microsoft.com/en-us/web-iq/overview) |
| Web IQ enabled for the subscription | Creating the account fails with a "not enabled" error until it is | [Deploy with the Azure CLI](https://learn.microsoft.com/en-us/web-iq/get-started/deploy-azure-cli) |
| A Web IQ resource and an AppID | Metering and billing; the AppID sets the APIs, rate limit and keys | [Overview](https://learn.microsoft.com/en-us/web-iq/overview) |
| An API key or an Entra app bound to the AppID | Authentication. Both are set up in the Web IQ Developer Portal, which has no API | [Quickstart](https://learn.microsoft.com/en-us/web-iq/get-started/quickstart) |

## Licensing and cost notes

| IQ | Billing model | Notes |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | Usage-based, shared Copilot Credits | Independent of Microsoft 365 Copilot licensing; custom and third-party agents are billed by usage |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ | Fabric capacity, plus Copilot licences for the Microsoft 365 integrations | Chat and Cowork need a Microsoft 365 Copilot Premium license, and Cowork also needs usage-based billing; ontology discovery was nonbillable at the page date ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | Search tier plus model tokens | A free tier and a free token allocation exist for starting out; Foundry IQ Serverless was announced for December 2026 |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | Per call through the Web IQ resource | Paid subscription required; check the [pricing page](https://learn.microsoft.com/en-us/web-iq/resources/pricing) |

## Regions, clouds and availability

![Preview](./assets/badges/preview.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

The offline click-through has no region. The one-command deployment creates its Azure resources in one region (`swedencentral` by default), and three things decide whether a region works: the two models, an Azure AI Search tier that offers agentic retrieval, and your quota. The Fabric capacity is separate and can sit in any region where Fabric capacities are offered. The tables are a snapshot from 2026-12-18, checked against the management APIs of the subscription used for the live run and against [Microsoft Learn](https://learn.microsoft.com/en-us/azure/search/search-region-support). Availability moves, so verify at deployment time with the commands below.

### Pick a region

| Tier | Regions | What was checked | Use when |
|---|---|---|---|
| **1: deployed and tested** | `swedencentral` | Both models in Global Standard, Azure AI Search Basic, agentic retrieval and semantic ranker. The live run in [04](./04-testing.md#live-validation) deployed here | The default. Start here unless data residency says otherwise |
| **2: checked, not deployed** | `westus3`, `centralus`, `southcentralus`, `northcentralus`, `eastus`, `westus`, `uksouth`, `francecentral`, `switzerlandnorth`, `italynorth`, `polandcentral`, `spaincentral`, `australiaeast`, `japaneast`, `koreacentral`, `canadaeast` | Both models in Global Standard, Basic offered, agentic retrieval and semantic ranker listed. `canadaeast` has no query rewrite | You need another geography. `-Action Check` reads your quota for the region before anything is created |
| **3: avoid** | `eastus2`, `germanywestcentral`, `westus2`, `norwayeast`, `southindia` | `eastus2` and `germanywestcentral`: Microsoft Learn marks them in high demand for new Search services, and the offerings API lists no Free or Basic tier. `westus2`: the models are not listed as Global Standard for the subscription checked. `norwayeast` and `southindia`: no agentic retrieval or semantic ranker | Pick a Tier 1 or Tier 2 region instead |

### Component availability

| | Component | What limits where it can run | On 2026-12-18 |
|---|---|---|---|
| <img src="./assets/icons/foundry-models.svg" width="20" alt=""/> | `gpt-5.4` and `text-embedding-3-large`, Global Standard | The region must list both models for your subscription, and you need quota | Listed in 21 of the 22 regions checked (all but `westus2`). Scheduled to retire on 2027-09-02 and 2028-02-09 |
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> | Azure AI Search, Basic | A region that offers the tier and agentic retrieval | The Tier 1 and Tier 2 regions above. Not `eastus2`, `germanywestcentral`, `norwayeast` or `southindia` |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> | Fabric capacity (F2) | Any region where Fabric capacities are offered; it does not have to match the Azure region | 54 regions listed for the subscription. The live run paired a West US 3 capacity with `swedencentral` resources, and the lakehouse, graph, semantic model and report were created normally |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> | Fabric ontology ![Preview](./assets/badges/preview.svg) | A tenant setting, and a tenant home region that supports all Fabric workloads | The setting was off in the live run, so the ontology was not created |

> [!WARNING]
> **Model currency.** Microsoft's template pins `gpt-5.4` (version `2026-03-05`) and `text-embedding-3-large` (version `1`). The management API lists them as retiring on 2027-09-02 and 2028-02-09. If you present after mid-2027, check the [model retirement schedule](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule) and move the pin or the deployments first ([12](./12-configuration-reference.md#azd-settings-the-script-applies) lists the sample's `AZURE_AI_PROJECT_DEPLOYMENTS` switch).

### What each IQ documents

| IQ | What is documented | Verify with |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | No complete regional or sovereign-cloud matrix was found; Cowork is available in GCC but its Business apps connector sign-in is not | The [Work IQ overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/) and your Microsoft 365 admin center |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ | The IQ MCP needs a tenant home region that supports all Fabric workloads and is not available in Power BI-only regions or sovereign clouds | The [Fabric IQ MCP page](https://learn.microsoft.com/en-us/fabric/iq/connectors/fabric-iq-mcp) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | A supported Azure AI Search region; agentic retrieval has its own list | The [region support page](https://learn.microsoft.com/en-us/azure/search/search-region-support) |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | No regional-residency or EU Data Boundary commitment; China uses a different base URL | The [FAQ](https://learn.microsoft.com/en-us/web-iq/resources/faq) and [supported languages and regions](https://learn.microsoft.com/en-us/web-iq/reference/supported-languages-regions) |

> [!NOTE]
> The deployment script targets the Azure public cloud. Azure Government and Azure operated by 21Vianet are not tested and are not supported by it.

<details><summary><b>Verify regions, models and Search tiers before you deploy (read-only)</b></summary>

Sign in with azd to the tenant you intend, then call the management APIs with that token. Nothing here creates a resource. The first call shows the two models, whether Global Standard is offered and when each retires. The second lists the Azure AI Search tiers and features a region offers; it uses a preview API version, so its shape can change.

```powershell
$tenant = '<TENANT_ID>'; $sub = '<SUBSCRIPTION_ID>'; $region = 'swedencentral'
azd auth login --tenant-id $tenant
$token = (azd auth token --scope https://management.azure.com/.default --tenant-id $tenant --output json | ConvertFrom-Json).token
$h = @{ Authorization = "Bearer $token" }

# Models: Global Standard and retirement date in one region
$m = Invoke-RestMethod -Headers $h -Uri "https://management.azure.com/subscriptions/$sub/providers/Microsoft.CognitiveServices/locations/$region/models?api-version=2024-10-01"
$m.value | Where-Object { $_.model.name -in 'gpt-5.4', 'text-embedding-3-large' } | ForEach-Object {
    [pscustomobject]@{ Model = $_.model.name; Version = $_.model.version; GlobalStandard = ($_.model.skus.name -contains 'GlobalStandard'); Retires = ([datetime]$_.model.deprecation.inference).ToString('yyyy-MM-dd') }
} | Sort-Object Model -Unique | Format-Table -AutoSize

# Azure AI Search: tiers and features offered in one region (preview API, read-only)
$o = Invoke-RestMethod -Method Post -Headers ($h + @{ 'Content-Type' = 'application/json' }) -Uri 'https://management.azure.com/providers/Microsoft.Search/fetchOfferings?api-version=2026-09-01-preview' -Body '{}'
$r = $o.regions | Where-Object regionName -eq $region
'tiers:    ' + ($r.skus.sku.name -join ', ')
'features: ' + ($r.features.name -join ', ')
```

Expected for `swedencentral` on 2026-12-18: both models with `GlobalStandard` true and retirement dates 2027-09-02 and 2028-02-09; Search tiers that include `basic`; and `SemanticSearch` among the features. An empty `tiers` line means the region offers no new service. With the Azure CLI instead, `az login --tenant <TENANT_ID>`, then `az account set --subscription <SUBSCRIPTION_ID>`, then the command below lists where Azure AI Search can be created:

```powershell
az provider show --namespace Microsoft.Search --subscription <SUBSCRIPTION_ID> `
  --query "resourceTypes[?resourceType=='searchServices'].locations | [0]" -o tsv
```

</details>

> [!WARNING]
> Previews have no SLA and "aren't meant for production use". Several live paths in this pattern are previews: the Fabric ontology and Graph, the Ontology MCP, the Foundry IQ remote Work IQ, Fabric and MCP sources, and the Copilot Studio Foundry IQ and Fabric IQ connections.

## Pre-flight checklist

Work through it for each IQ you plan to show live. Tick only what you have confirmed in your own tenant.

- [ ] I know which IQs I will show live and which I will show with the offline click-through.
- [ ] `./scripts/live/live-demo.ps1 -Action Check` ends with no FAIL rows against my tenant and subscription.
- [ ] The region I chose is in Tier 1 or Tier 2 above, and the verify snippet shows both models and a Basic Search tier there today.
- [ ] azd (not just the Azure CLI) is signed in to the intended tenant; the `azd tenant` row of `Check` says so.
- [ ] Work IQ: the Work IQ app exists (`-Action WorkIqSetup`), billing and a spending policy are in place, I have signed in (`-Action SignIn`), and the three seed emails are in my Inbox.
- [ ] Fabric IQ: capacity is paid F2 or higher, a Fabric administrator has turned on the ontology tenant setting, and I have Read and Build on the semantic model.
- [ ] Foundry IQ: the search service is in a supported region, a knowledge base exists, and a test user who should not see a document is available.
- [ ] Web IQ: the subscription is paid and Web IQ is enabled for it, the account exists (`-Action WebIqSetup`), and the key is saved (`-Action WebIqKey`).
- [ ] I have read the status line for each path I will show and noted its date.
- [ ] Identifiers are recorded in `demo-ids.local.json`, not in any committed file.
- [ ] I know how to stop the billing: `-Action Pause` for the Fabric capacity and `-Action Teardown` for everything.

> [!TIP]
> Do the checklist the day before, then repeat the two lines that can change overnight: the status line for each path you will show, and your sign-in context.

---

Next: [03 - Run the demo](./03-run-the-demo.md) →

*Last updated: 2026-12-22*
