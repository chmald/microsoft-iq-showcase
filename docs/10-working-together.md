[README](../README.md) › [Documentation map](../README.md#documentation-map) › 10 Working together

# 10 - Working together: one question, four IQs

<p>
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/copilot-studio.svg" width="40" alt="Copilot Studio"/>&nbsp;
<img src="./assets/icons/foundry-agent-service.svg" width="40" alt="Foundry Agent Service"/>&nbsp;
<img src="./assets/icons/code.svg" width="40" alt="Custom agents"/>
</p>

![Work IQ](./assets/badges/work-iq.svg) ![Fabric IQ](./assets/badges/fabric-iq.svg) ![Foundry IQ](./assets/badges/foundry-iq.svg) ![Web IQ](./assets/badges/web-iq.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

This page shows how the four IQs work together on a single business question, which two composition patterns Microsoft documents, where each IQ is documented to work today, and how to choose. It is the page to forward when someone asks "so how do they connect?". The example story is illustrative: it is built from Microsoft's public sample data about a fictional retailer and is not live product output. Statuses were read from Microsoft Learn on 2026-12-18 and are quoted per access path.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/users.svg" width="24" alt=""/> | The story | One question needs four kinds of context, so the agent asks each IQ the part it is best at. |
| <img src="./assets/icons/code.svg" width="24" alt=""/> | Pattern A | The agent calls each IQ through its own endpoint and merges the evidence. |
| <img src="./assets/icons/foundry-iq.svg" width="24" alt=""/> | Pattern B | The agent calls one Foundry IQ knowledge base that queries indexed content and remote sources, including Work IQ, Fabric and the web. |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | Choosing | Start with A for full capability on generally available paths; add B for one retrieval endpoint. |
| <img src="./assets/icons/alerts.svg" width="24" alt=""/> | Caution | Status differs by path, and announcements sometimes run ahead of reference pages. |

## The story: one question, four IQs

[![One question, four IQs](./assets/one-question-four-iqs.png)](./assets/one-question-four-iqs.png)

<sub>Editable source: [`assets/one-question-four-iqs.drawio`](./assets/one-question-four-iqs.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

A regional operations manager at Zava DIY, a fictional home-improvement retailer in Washington State, asks: "Seattle reports the Professional Claw Hammer is out of stock. What are colleagues asking for, which stores can cover it, and who must approve an emergency reorder?" No single source can answer it.

| Step | Lane | What the agent asks | Example evidence (illustrative) |
|---|---|---|---|
| **1** | <img src="./assets/icons/users.svg" width="24" alt=""/> | A person asks in an agent surface. | The question above. |
| **2** | <img src="./assets/icons/copilot.svg" width="24" alt=""/> | The agent splits it into four sub-questions, one per IQ. | A short plan. |
| **3** | <img src="./assets/icons/m365-people.svg" width="24" alt=""/> | Work IQ: what are colleagues saying about the hammer, and what have they asked for? | Three emails: an empty shelf for three days, a weekly report that flags Seattle, and a contractor who needs five units by Friday. |
| **4** | <img src="./assets/icons/fabric.svg" width="24" alt=""/> | Fabric IQ: how many does Seattle really have, and which stores can cover it? | A graph of stores, inventory, products, suppliers and categories, with stock per store and two suppliers' lead times. |
| **5** | <img src="./assets/icons/foundry-iq.svg" width="24" alt=""/> | Foundry IQ: which roles are responsible for inventory strategy and budget oversight? | Cited passages from the role library, a sample HR document. |
| **6** | <img src="./assets/icons/web-globe.svg" width="24" alt=""/> | Web IQ: is there current news about hammer recalls or hand-tool supply delays? | Two illustrative, timestamped results from fictional publishers. |
| **7** | <img src="./assets/icons/file.svg" width="24" alt=""/> | The agent combines the evidence and cites each lane. | A grounded answer with citation chips: Seattle is at its reorder point, not at zero, and other stores can cover a transfer. |
| **8** | <img src="./assets/icons/policy.svg" width="24" alt=""/> | A person approves the actions. | Transfer 50 hammers from Tacoma to Seattle, hold 5 units for the contractor, ask the Chief Operating Officer to approve an emergency reorder with the 3-day supplier. |

> [!NOTE]
> The figures come from Microsoft's public sample data about a fictional retailer. The emails and role passages are paraphrased, and the web results are invented and marked illustrative. The offline [click-through](../samples/click-through/index.html) plays the story step by step and is not live product output; [11 - Demo walkthrough](./11-demo-walkthrough.md) is the presenter script.

### Where the lanes disagree

Work IQ says what colleagues believe. Fabric IQ says what the data shows. The click-through is built around that gap.

| Claim in the emails | What the data shows | Lane |
|---|---|---|
| Seattle shows zero stock | 41 on hand minus 11 reserved leaves 30 available, exactly the reorder point of 30 | Fabric IQ |
| Bellevue and Redmond seem to have units | Neither stocks the hammer, and neither does Kirkland | Fabric IQ |
| Tacoma or Online may have surplus | Tacoma has 106 available, Online 78, Everett 72 and Spokane 48 | Fabric IQ |
| Escalate to procurement for an emergency reorder if stores are low | A reorder takes 12 days from the primary supplier or 3 from the secondary | Fabric IQ |
| No email names an approver | The role library gives inventory strategy and budget to the Chief Operating Officer | Foundry IQ |

> [!IMPORTANT]
> The sample ontology defines entity types, properties and relationships only. It has no rules, no actions and no operations agent. The "How the agent reads the data" line on the Fabric IQ step is the agent's own reading of the numbers, and anything that moves stock waits for a person.

### Live equivalents in Microsoft's sample

| IQ | In the click-through | Live equivalent |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | Three emails about the hammer | The three seeded test emails ([13](./13-live-deployment.md#seed-the-work-iq-mailbox)) |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | A graph of five entity types and stock per store | The ontology over a lakehouse, which the sample calls Contoso DIY ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | Two role passages with citations | The HR role library in a Foundry IQ knowledge base |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | Two illustrative results | Any current question; live results vary |

## Pattern A: the agent fans out

The agent decides which IQs to call and holds the plan. Each IQ is reached through its own documented endpoint, so you get the full capability of each, including actions and agent-to-agent conversations.

| IQ | How the agent reaches it | Identity to pass | Status of the path |
|---|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | Remote MCP server (`ask`, `fetch`, `get_schema`, `search_paths`, `retrieve` and entity actions), A2A, REST or the CLI | Delegated user token; OBO is supported; application-only is not | `retrieve` ![Preview](./assets/badges/preview.svg); CLI ![GA](./assets/badges/ga.svg) |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | Fabric IQ MCP for Power BI, Ontology MCP, or a published data agent | Delegated OAuth through Entra; the data agent runs as the requesting user | Fabric IQ MCP ![GA](./assets/badges/ga.svg); Ontology MCP ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | Knowledge base: `knowledge_base_retrieve` MCP tool, REST or Azure AI Search SDKs | The end user's identity, passed explicitly so ACLs can trim results | Mixed by API and feature |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | `POST https://api.microsoft.ai/v3/search/web`, or MCP at `https://api.microsoft.ai/v3/mcp` (tool `auto`), or an SDK | API key (`x-apikey` header) or an Entra token bound to an AppID | Core APIs ![GA](./assets/badges/ga.svg); Commerce ![Private preview](./assets/badges/private-preview.svg) |

Sources: [Work IQ MCP overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/mcp/overview), [Fabric IQ MCP](https://learn.microsoft.com/en-us/fabric/iq/connectors/fabric-iq-mcp), [Foundry IQ agent connection](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect), [Web IQ quickstart](https://learn.microsoft.com/en-us/web-iq/get-started/quickstart) and [Web IQ MCP](https://learn.microsoft.com/en-us/web-iq/integrations/mcp).

> [!TIP]
> **See pattern A running.** The [live app](./14-live-app.md) is a small pattern A: a local server reaches each IQ through the endpoint in the table above, as the right identity (Work IQ with your own sign-in, Fabric IQ and Foundry IQ with your azd identity, Web IQ with your key), and a model in your Foundry project merges the evidence into one cited answer. It adds no new capability to any IQ; it shows what the merge looks like. On 2026-12-22 it ran against the demo tenant: Fabric IQ, Foundry IQ and Web IQ answered and the answer cited them, while Work IQ's credits had run out, so the answer named that gap instead of guessing ([14](./14-live-app.md#the-page-region-by-region)).

## Pattern B: one Foundry IQ knowledge base

A knowledge base groups knowledge sources. Indexed sources are ingested into Azure AI Search. Remote sources are queried at retrieval time: "Content is never ingested into Foundry IQ. Instead, it's retrieved at query time via each platform's native APIs", and the engine "surfaces results alongside any indexed knowledge sources in the same response" ([knowledge source catalog](https://learn.microsoft.com/en-us/azure/search/agentic-knowledge-source-overview)).

| Source | Kind | Why it matters for Microsoft IQ | Status |
|---|---|---|---|
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> Search index | Indexed | Wrap an existing index | |
| <img src="./assets/icons/storage.svg" width="20" alt=""/> Azure Blob | Indexed | Documents and policies | |
| <img src="./assets/icons/sql-database.svg" width="20" alt=""/> Azure SQL | Indexed | Rows become logical documents | |
| <img src="./assets/icons/file.svg" width="20" alt=""/> File | Indexed | Upload files directly, no external storage | |
| <img src="./assets/icons/onelake.svg" width="20" alt=""/> OneLake | Indexed | A lakehouse as a source | |
| <img src="./assets/icons/m365-files.svg" width="20" alt=""/> Indexed SharePoint | Indexed | Managed ingestion of SharePoint sites | ![GA](./assets/badges/ga.svg) |
| <img src="./assets/icons/m365-files.svg" width="20" alt=""/> Remote SharePoint | Remote | Query SharePoint in place | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/fabric-data-agent.svg" width="20" alt=""/> Fabric data agent | Remote | Answers from a Fabric data agent | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/fabric-graph.svg" width="20" alt=""/> Fabric ontology | Remote | Entity and relationship answers | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | Remote | Organizational intelligence from Work IQ | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/toolbox.svg" width="20" alt=""/> MCP server | Remote | Live, tool-backed results from an external MCP server | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web | Remote | Real-time grounding data from Microsoft Bing | |

> [!IMPORTANT]
> The Web knowledge source retrieves data "from Microsoft Bing"; its page warns that data can flow outside the Azure compliance and geographic boundary. It is a different surface from the Web IQ APIs. The Foundry tools documentation separately says the Web Search tool in Foundry is powered by Web IQ. Do not describe the two as the same thing.

> [!NOTE]
> Remote knowledge sources have no backing index, so they do not return citation URLs. Indexed sources can.

## Choosing between the patterns

[![Two ways to combine the IQs](./assets/composition-patterns.png)](./assets/composition-patterns.png)

<sub>Editable source: [`assets/composition-patterns.drawio`](./assets/composition-patterns.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Criteria | A. The agent fans out | B. One Foundry IQ knowledge base |
|---|---|---|
| Control over the plan | Full: you write the orchestration | Delegated to agentic retrieval |
| Calls your agent makes | One connection per IQ | One knowledge base |
| Actions (create, update) | Depends on the IQ: Work IQ tools can create, update and delete; Fabric IQ MCP is read-only; Fabric operations agents trigger governed actions | Returns retrieved content; an MCP server knowledge source can invoke tools you configure ![Preview](./assets/badges/preview.svg) |
| Conversations between agents | Work IQ A2A | Not applicable |
| Citations | Per IQ | Indexed sources return citation URLs; remote sources do not |
| Path maturity | Choose generally available paths per IQ | Core mixed; Work IQ, Fabric and MCP sources are ![Preview](./assets/badges/preview.svg) |
| **Recommendation** | **Default for demos and first builds** | **Add when one retrieval endpoint matters more than preview risk** |

> [!TIP]
> The recommendation row is this pattern's guidance, not Microsoft's. A hybrid is common: an agent calls a knowledge base for documents and a Fabric data agent directly for live state.

## Where each IQ is documented to work

[![Integration matrix](./assets/iq-integration-matrix.png)](./assets/iq-integration-matrix.png)

<sub>Editable source: [`assets/iq-integration-matrix.drawio`](./assets/iq-integration-matrix.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

Agent surfaces. A dash means no direct documentation was found on 2026-12-18.

| IQ | Microsoft 365 Copilot | Copilot Cowork | Copilot Studio | Foundry Agent Service |
|---|---|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | In Copilot experiences for licensed users | Business apps plugin ![Preview](./assets/badges/preview.svg) | ![GA](./assets/badges/ga.svg) with the Microsoft Copilot harness | MCP path ![GA](./assets/badges/ga.svg); built-in A2A tool ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | Power BI answers ![GA](./assets/badges/ga.svg); data agents need a published Microsoft 365 agent | Reports and semantic models ![GA](./assets/badges/ga.svg); no ontologies or data agents | Semantic-model tool and ontology connector ![Preview](./assets/badges/preview.svg) | Ontology and semantic-model connections ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | - | - | Knowledge base as a tool ![Preview](./assets/badges/preview.svg) | `knowledge_base_retrieve` tool; connection ![Preview](./assets/badges/preview.svg), core mixed |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | - | - | - (the FAQ says an AgentID fits agents hosted in Copilot Studio) | Web Search tool powered by Web IQ ![GA](./assets/badges/ga.svg); MCP tool |

Programmatic paths.

| IQ | As a Foundry IQ knowledge source | Direct endpoints |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | Work IQ source ![Preview](./assets/badges/preview.svg) | MCP, A2A, REST and CLI; `retrieve` ![Preview](./assets/badges/preview.svg), CLI ![GA](./assets/badges/ga.svg) |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | Fabric ontology and Fabric data agent ![Preview](./assets/badges/preview.svg) | Fabric IQ MCP for Power BI ![GA](./assets/badges/ga.svg); Ontology MCP and REST ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | Not applicable: it is the knowledge base | Knowledge base REST, SDKs and MCP endpoint (mixed) |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | Web source (Microsoft Bing); a different surface from the Web IQ APIs | Core APIs over REST, MCP and SDKs ![GA](./assets/badges/ga.svg); Commerce ![Private preview](./assets/badges/private-preview.svg) |

> [!WARNING]
> Announcements and reference pages sometimes disagree. The Ignite 2026 post calls Work IQ `retrieve` and Business Applications in Work IQ generally available, while the [retrieve reference](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/mcp/retrieve) (updated 2026-11-20) still says "available in public preview" and the [Business Applications page](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/business-applications-work-iq) lists Dynamics 365 ERP as preview. Treat the reference page as the contract and confirm in your own tenant.

## Which IQ does the question need?

[![Which IQ decision flow](./assets/which-iq-decision-flow.png)](./assets/which-iq-decision-flow.png)

<sub>Editable source: [`assets/which-iq-decision-flow.drawio`](./assets/which-iq-decision-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Question | IQ | Why |
|---|---|---|
| What are colleagues asking for about the hammer? | Work IQ | The answer lives in colleagues' mail. |
| How many hammers does Seattle really have? | Fabric IQ | It is business state over governed data. |
| Which role owns inventory strategy and budget? | Foundry IQ | It is written in company documents, with a citation. |
| Is there a recall or a supply delay? | Web IQ | It is fresh outside information. |
| Seattle reports the hammer is out of stock. What now? | All four | The answer needs every kind of context. |

## Microsoft IQ, Agent 365 and Agent Factory

| Name | What it is | Use it for | Source |
|---|---|---|---|
| **Microsoft IQ** | The enterprise context layer that brings Work IQ, Fabric IQ, Foundry IQ and Web IQ together | Grounding agents in your organization's context | [Learn hub](https://learn.microsoft.com/en-us/microsoft-iq/) |
| **Agent 365** | A "centralized control plane" for agents | Governing and managing agents | [Service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) |
| **Microsoft Agent Factory** | A program that helps organizations build agents | Getting help to build, not a runtime | [Ignite 2025 blog](https://azure.microsoft.com/en-us/blog/azure-at-microsoft-ignite-2025-all-the-intelligent-cloud-news-explained/) |

## Presenter pitfalls

> [!WARNING]
> Status belongs to the access path, not the product name. The same IQ is generally available through one surface and in preview through another. Quote the path and the date.

> [!CAUTION]
> Never present the click-through as product output. It is illustrative, built from Microsoft's public sample data about a fictional retailer, and says so on every step.

> [!IMPORTANT]
> The generally available Fabric IQ MCP reads Power BI reports and semantic models only. It "doesn't currently support Fabric ontologies or data agents". Ontology access uses the separate Ontology MCP (preview) or a Foundry or Copilot Studio connector.

> [!NOTE]
> Learn more from Microsoft: the [Microsoft IQ Series](https://github.com/microsoft/iq-series), the [IQ Deep Dive notebooks](https://github.com/microsoft/iqdeepdive) (including a Web IQ as MCP knowledge source notebook) and the [Connect agents to Microsoft IQ](https://learn.microsoft.com/en-us/training/modules/connect-agents-microsoft-iq-github-copilot/) module.

---

Next: [11 - Demo walkthrough](./11-demo-walkthrough.md) →

*Last updated: 2026-12-22*
