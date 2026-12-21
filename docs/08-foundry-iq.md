[README](../README.md) › [Documentation map](../README.md#documentation-map) › 08 Foundry IQ

# 08 - Foundry IQ: knowledge bases and agentic retrieval

<p>
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/ai-search.svg" width="40" alt="Azure AI Search"/>&nbsp;
<img src="./assets/icons/foundry.svg" width="40" alt="Microsoft Foundry"/>&nbsp;
<img src="./assets/icons/foundry-agent-service.svg" width="40" alt="Foundry Agent Service"/>&nbsp;
<img src="./assets/icons/foundry-models.svg" width="40" alt="Foundry Models"/>&nbsp;
<img src="./assets/icons/storage.svg" width="40" alt="Azure Blob Storage"/>&nbsp;
<img src="./assets/icons/purview.svg" width="40" alt="Microsoft Purview"/>
</p>

![Foundry IQ](./assets/badges/foundry-iq.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

Foundry IQ gives agents curated institutional knowledge: policies, authoritative documents and reusable knowledge bases, returned with citations. Trimming to the person asking depends on configured ACLs and the user's token. This page covers what a knowledge base is, how agentic retrieval plans and searches, which agents can call it, what you need to run it and where the documented traps are. Facts were read from Microsoft Learn and the Ignite 2026 announcement on 2026-12-18.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="24" alt=""/> | What it is | "Azure AI Search is now Foundry IQ": agents query reusable, permission-aware knowledge bases ([concept page](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq)). |
| <img src="./assets/icons/ai-search.svg" width="24" alt=""/> | What is in a knowledge base | One or more knowledge sources plus retrieval settings; many agents can share one. |
| <img src="./assets/icons/foundry-models.svg" width="24" alt=""/> | How it retrieves | A model plans sub-queries, they run in parallel, results are reranked, and the caller gets extractive content or a synthesized answer. |
| <img src="./assets/icons/foundry-agent-service.svg" width="24" alt=""/> | How you reach it | REST, Azure AI Search SDKs and an MCP endpoint; Foundry Agent Service uses the `knowledge_base_retrieve` tool; Copilot Studio can add it as a tool. |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Who can see what | The end user's identity must be passed through, and ACLs must be configured. |

## What Foundry IQ is

[![Foundry IQ explained](./assets/foundry-iq-explained.png)](./assets/foundry-iq-explained.png)

<sub>Editable source: [`assets/foundry-iq-explained.drawio`](./assets/foundry-iq-explained.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Component | What it is | Notes |
|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Knowledge base** | The top-level resource that orchestrates retrieval | Defines which sources to query and the retrieval reasoning effort: minimal, low or medium |
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> **Knowledge sources** | Connections to indexed or remote content | Indexed sources are ingested into a search index; remote sources are queried in place |
| <img src="./assets/icons/foundry-models.svg" width="20" alt=""/> **Agentic retrieval** | A multi-query pipeline | Decomposes the question, runs sub-queries in parallel and reranks semantically; uses an optional model for planning |
| <img src="./assets/icons/foundry-agent-service.svg" width="20" alt=""/> **Callers** | Foundry Agent Service, Microsoft Agent Framework and custom apps | Call the knowledge base REST API or the Azure AI Search SDKs |

> [!NOTE]
> **Naming.** Microsoft Learn and the pricing page now title the service *Foundry IQ (Azure AI Search)*. The Azure resource type (`Microsoft.Search/searchServices`), the SDK names and Microsoft's sample repositories still say Azure AI Search. This pattern says **Azure AI Search** for the Azure resource you create and pay for, and **Foundry IQ** for the knowledge-base capability on it.

## Agentic retrieval step by step

| Step | | What happens | Detail |
|---|---|---|---|
| **1** | <img src="./assets/icons/foundry-models.svg" width="28" alt=""/> | Plan | At low or medium effort a model decomposes the question and selects sources; minimal effort skips model planning and queries every candidate source |
| **2** | <img src="./assets/icons/ai-search.svg" width="28" alt=""/> | Search in parallel | "All subqueries run simultaneously" across the selected sources: keyword, vector or hybrid for indexed ones, native APIs for remote ones |
| **3** | <img src="./assets/icons/foundry-iq.svg" width="28" alt=""/> | Rerank | Semantic reranking combines the most relevant results from the queried sources |
| **4** | <img src="./assets/icons/file.svg" width="28" alt=""/> | Return | Extractive content or a model-synthesized answer, with citations for indexed sources |

Source: [agentic retrieval overview](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-overview). The full list of source kinds, including remote Work IQ, Fabric ontology, Fabric data agent, Web and MCP server sources, is in [10 - Working together](./10-working-together.md#pattern-b-one-foundry-iq-knowledge-base).

## Indexed or remote sources

| Criteria | Indexed source | Remote source |
|---|---|---|
| Where content lives | Ingested into an Azure AI Search index | Stays in the platform; retrieved at query time |
| How it is queried | Keyword, vector or hybrid on your service | The platform's native APIs |
| Citations | Service-generated citation URLs can be returned | No citation URLs: there is no backing index |
| Freshness | Scheduled indexer runs refresh incrementally | Real time from the source |
| Permissions | ACL sync for supported sources | The platform enforces its own, such as SharePoint through Microsoft 365 |
| Status | Indexed SharePoint ![GA](./assets/badges/ga.svg) | Most remote sources ![Preview](./assets/badges/preview.svg) |
| **Recommendation** | **Use for curated documents you want cited** | **Use when freshness and in-place permissions matter more than citation links** |

The recommendation row is guidance from this pattern, not Microsoft guidance.

## Connecting agents

| Surface | How it connects | Status |
|---|---|---|
| **Foundry Agent Service** | A RemoteTool connection to the knowledge base MCP endpoint; the agent calls `knowledge_base_retrieve` ([guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect)) | Connection ![Preview](./assets/badges/preview.svg); model-backed planning and synthesis ![GA](./assets/badges/ga.svg) in Search REST `2026-10-01` |
| **Copilot Studio** | Add the knowledge base as a tool for agents built with the Microsoft Copilot harness; one Foundry IQ connection per agent; authenticate with an API key, client certificate, service principal or Microsoft Entra ID Integrated ([guide](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/foundry-iq-connect)) | ![Preview](./assets/badges/preview.svg) per What's new |
| **Custom apps** | Knowledge base REST API or Azure AI Search SDKs, or the MCP endpoint from a compatible client | Mixed by API version and feature |

> [!NOTE]
> At Ignite 2026 Microsoft announced knowledge graphs in Foundry IQ (![Preview](./assets/badges/preview.svg)), Microsoft Retriever 1 (![Preview](./assets/badges/preview.svg)) and Foundry IQ Serverless, with general availability planned for December 2026 ([announcement](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)). Check the current tier and pricing page before you quote any of them.

## Prerequisites and billing

| Requirement | Detail |
|---|---|
| Region | A supported region; supported regions also offer retrieval on the Free tier ([region support](https://learn.microsoft.com/en-us/azure/search/search-region-support)) |
| Semantic configuration | Required for indexed sources |
| Tier | Basic or higher is required for managed-identity model access |
| Models | A chat model if you want model-assisted planning or synthesis; an embedding model for vectorization |
| Roles | Search Service Contributor to create; Search Index Data Reader to retrieve (service-scoped for MCP); model-access roles |
| Free allowance | The Free retrieval plan has a monthly token allowance; after it is used, paid-usage requests return HTTP 402 unless an eligible service switches to Standard |
| Model tokens | Billed separately from retrieval |

For a low-cost start, the concept page suggests the Microsoft Foundry portal with the free tier and a free allocation of tokens for agentic retrieval.

## Security and trust

| Control | What the documentation says |
|---|---|
| Identity | Queries can run under the caller's Microsoft Entra identity for end-to-end permission enforcement |
| ACLs | Must be supported and configured; they "aren't automatically honored" ([FAQ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/foundry-iq-faq)) |
| Sensitivity labels | Microsoft Purview labels are honored; indexed label enforcement is ![Preview](./assets/badges/preview.svg) |
| Remote SharePoint | Enforces permissions through Microsoft 365 and requires a Microsoft 365 Copilot license |
| Network | A private connection from an agent to Foundry IQ does not automatically protect the search connections to sources, embedding models or query-planning models; managed identity and RBAC control access |

> [!WARNING]
> If the user token is missing, the agent guide warns that results can come back unfiltered. Pass the end user's identity with every request and test with a user who should not see a document.

> [!IMPORTANT]
> The Web knowledge source retrieves from Microsoft Bing and warns that data can flow outside the Azure compliance and geographic boundary. It is not the Web IQ API ([09 - Web IQ](./09-web-iq.md#web-iq-in-foundry-two-different-paths)).

## Pitfalls

| Pitfall | Detail |
|---|---|
| Counting IQs | The concept page says "three IQ workloads"; the hub and Ignite 2026 say four |
| Old harness name | The page says "GitHub Copilot harness"; current Copilot Studio pages say Microsoft Copilot harness |
| Sample versions | The public agentic retrieval notebook may use an older API version than the current connection guide; check versions before you reuse code |
| Web answers | The FAQ says web needs answer synthesis, while the Web source guide documents an extractive cited-summary mode |

> [!TIP]
> Start from the [agentic retrieval notebook](https://github.com/Azure-Samples/azure-search-python-samples/tree/main/agentic-retrieval-pipeline-example) and the [Get started with Foundry IQ](https://learn.microsoft.com/en-us/training/modules/get-started-foundry-iq/) module.

---

Next: [09 - Web IQ](./09-web-iq.md) →

*Last updated: 2026-12-18*
