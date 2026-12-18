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

![Offline](./assets/badges/offline.svg) ![Preview](./assets/badges/preview.svg) ![Static only](./assets/badges/static-only.svg)

The offline click-through needs a browser and nothing else. Live segments, where you show a real IQ in your own tenant, need licences, capacity, roles and sometimes a paid Azure subscription. This page lists what each IQ requires, what it costs in qualitative terms, where regional and cloud limits apply, and a pre-flight checklist. Requirements were read from Microsoft Learn on 2026-12-18; they change, so each row links its source.

## At a glance

| | Path | What you need |
|---|---|---|
| <img src="./assets/icons/file.svg" width="24" alt=""/> | Offline click-through | A browser. No tenant, no network, no licences |
| <img src="./assets/icons/m365-people.svg" width="24" alt=""/> | Work IQ live | A Microsoft 365 tenant, delegated sign-in, admin enablement and consent, usage-based billing |
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | Fabric IQ live | A paid Fabric capacity (F2 or higher) for ontologies and data agents, tenant settings, Read and Build on the semantic model |
| <img src="./assets/icons/foundry-iq.svg" width="24" alt=""/> | Foundry IQ live | An Azure subscription and an Azure AI Search service; a Microsoft Foundry project and a model deployment when you connect agents or want model-assisted retrieval |
| <img src="./assets/icons/web-globe.svg" width="24" alt=""/> | Web IQ live | A paid Azure subscription (credits do not work), a Web IQ resource and an AppID |

> [!TIP]
> Rehearse offline first. The click-through shows every step of the story with synthetic data, so you can decide which IQs are worth the effort of a live segment.

> [!NOTE]
> Microsoft publishes sample data and deployment templates for live runs. [13 - Live demo data](./13-live-demo-data.md) lists what they deploy and the prerequisites they add to the ones above.

## Prerequisites map

[![Prerequisites map](./assets/prerequisites-map.png)](./assets/prerequisites-map.png)

<sub>Editable source: [`assets/prerequisites-map.drawio`](./assets/prerequisites-map.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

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
| Tenant settings | "Users can create Fabric items" and "Users can create ontology (preview) items" ![Preview](./assets/badges/preview.svg) | [Ontology settings](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview-tenant-settings) |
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

### Web IQ

| Requirement | Why | Source |
|---|---|---|
| A paid Azure subscription | "Azure credits don't work for Web IQ" | [Overview](https://learn.microsoft.com/en-us/web-iq/overview) |
| A Web IQ resource and an AppID | Metering and billing; the AppID sets the APIs, rate limit and keys | [Overview](https://learn.microsoft.com/en-us/web-iq/overview) |
| An API key or an Entra app bound to the AppID | Authentication | [Quickstart](https://learn.microsoft.com/en-us/web-iq/get-started/quickstart) |

## Licensing and cost notes

| IQ | Billing model | Notes |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | Usage-based, shared Copilot Credits | Independent of Microsoft 365 Copilot licensing; custom and third-party agents are billed by usage |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ | Fabric capacity, plus Copilot licences for the Microsoft 365 integrations | Chat and Cowork need a Microsoft 365 Copilot Premium license, and Cowork also needs usage-based billing; ontology discovery was nonbillable at the page date ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | Search tier plus model tokens | A free tier and a free token allocation exist for starting out; Foundry IQ Serverless was announced for December 2026 |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | Per call through the Web IQ resource | Paid subscription required; check the [pricing page](https://learn.microsoft.com/en-us/web-iq/resources/pricing) |

## Regions, clouds and availability

This pattern provisions nothing, so there is no regional recommendation to make. Use the matrix to decide whether a live segment is possible in your tenant. It is a snapshot from 2026-12-18; verify at presentation time.

| IQ | What is documented | Verify with |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | No complete regional or sovereign-cloud matrix was found; Cowork is available in GCC but its Business apps connector sign-in is not | The [Work IQ overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/) and your Microsoft 365 admin center |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ | The IQ MCP needs a tenant home region that supports all Fabric workloads and is not available in Power BI-only regions or sovereign clouds | The [Fabric IQ MCP page](https://learn.microsoft.com/en-us/fabric/iq/connectors/fabric-iq-mcp) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | A supported Azure AI Search region; agentic retrieval has its own list | The [region support page](https://learn.microsoft.com/en-us/azure/search/search-region-support) |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | No regional-residency or EU Data Boundary commitment; China uses a different base URL | The [FAQ](https://learn.microsoft.com/en-us/web-iq/resources/faq) and [supported languages and regions](https://learn.microsoft.com/en-us/web-iq/reference/supported-languages-regions) |

<details><summary><b>Check which regions can host an Azure AI Search service</b></summary>

Authenticate to the tenant and subscription you intend to use, then confirm the context before you query anything. This lists where the Azure AI Search resource type can be created; agentic retrieval has its own supported-region list, so confirm that on the region support page.

```powershell
az login --tenant <TENANT_ID>
az account set --subscription <SUBSCRIPTION_ID>
az account show --query "{tenant:tenantId, subscription:id, name:name}" -o table

az provider show --namespace Microsoft.Search --subscription <SUBSCRIPTION_ID> `
  --query "resourceTypes[?resourceType=='searchServices'].locations | [0]" -o tsv
```

</details>

> [!WARNING]
> Previews have no SLA and "aren't meant for production use". Several live paths in this pattern are previews: the Fabric ontology and Graph, the Ontology MCP, the Foundry IQ remote Work IQ, Fabric and MCP sources, and the Copilot Studio Foundry IQ and Fabric IQ connections.

## Pre-flight checklist

Work through it for each IQ you plan to show live. Tick only what you have confirmed in your own tenant.

- [ ] I know which IQs I will show live and which I will show with the offline click-through.
- [ ] My Azure CLI is signed in to the intended tenant and subscription (`az account show` matches).
- [ ] Work IQ: the signed-in user is delegated, an admin has enabled and consented, and billing and a spending policy are in place.
- [ ] Fabric IQ: capacity is paid F2 or higher, the ontology tenant settings are on, and I have Read and Build on the semantic model.
- [ ] Foundry IQ: the search service is in a supported region, a knowledge base exists, and a test user who should not see a document is available.
- [ ] Web IQ: the subscription is paid, the Web IQ resource and AppID exist, and I have checked eligibility.
- [ ] I have read the status line for each path I will show and noted its date.
- [ ] Identifiers are recorded in `demo-ids.local.json`, not in any committed file.

> [!TIP]
> Do the checklist the day before, then repeat the two lines that can change overnight: the status line for each path you will show, and your sign-in context.

---

Next: [03 - Run the demo](./03-run-the-demo.md) →

*Last updated: 2026-12-18*
