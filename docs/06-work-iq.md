[README](../README.md) › [Documentation map](../README.md#documentation-map) › 06 Work IQ

# 06 - Work IQ: how work becomes context for agents

<p>
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/m365-mail.svg" width="40" alt="Mail"/>&nbsp;
<img src="./assets/icons/m365-calendar.svg" width="40" alt="Meetings and calendar"/>&nbsp;
<img src="./assets/icons/m365-files.svg" width="40" alt="Files and sites"/>&nbsp;
<img src="./assets/icons/m365-audience.svg" width="40" alt="Chats"/>&nbsp;
<img src="./assets/icons/dataverse.svg" width="40" alt="Business data"/>&nbsp;
<img src="./assets/icons/copilot-studio.svg" width="40" alt="Copilot Studio"/>
</p>

![Work IQ](./assets/badges/work-iq.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

Work IQ gives agents live understanding of how employees work: people, collaboration and workflows across Microsoft 365 and connected systems, always trimmed to the signed-in user. This page covers what it understands, the four building blocks, every documented way to reach it with its status, identity and billing, and how it differs from calling Microsoft Graph directly. Facts were read from Microsoft Learn on 2026-12-18.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="24" alt=""/> | What it is | A "workplace intelligence layer" that lets agents "access and reason over organizational and business data, context, and tools" ([overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/)). |
| <img src="./assets/icons/m365-files.svg" width="24" alt=""/> | What it knows | Mail, meetings, calendar, files, Teams messages and people, plus Dynamics 365 and Power Platform business data and connected systems. |
| <img src="./assets/icons/code.svg" width="24" alt=""/> | How you reach it | A remote MCP server, an A2A endpoint, a REST API and a CLI; also built into Copilot Studio, Foundry and Microsoft 365 Copilot. |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Who it acts as | The signed-in user only. Application-only access is not supported. |
| <img src="./assets/icons/cost-management.svg" width="24" alt=""/> | What it costs | Usage-based billing, independent of Microsoft 365 Copilot licensing; shared Copilot Credits. |

## What Work IQ is

[![Work IQ explained](./assets/work-iq-explained.png)](./assets/work-iq-explained.png)

<sub>Editable source: [`assets/work-iq-explained.drawio`](./assets/work-iq-explained.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

Work IQ "continuously builds a semantic understanding across Microsoft 365 and external systems with built-in, permission-aware governance". Copilot Studio describes three layers, Data, Memory and Inference ([Copilot Studio guide](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-work-iq)); Memory was announced at Ignite 2026 as a public preview capability.

| Building block | What it does | How agents use it |
|---|---|---|
| **Chat** | Conversational intelligence: A2A for agent-to-agent collaboration and REST for web apps | Delegate work, keep continuity and receive Copilot-quality responses |
| **Context** | Work IQ assembles and grounds context internally across organizational and business data | Agents get agent-ready inputs without stitching raw signals or running retrieval pipelines |
| **Tools** | The Work IQ MCP exposes a small set of generic tools that act on resource paths | Agents read and act through simple verbs and discover schemas at runtime |
| **Workspaces** | SharePoint Embedded working storage inside the Microsoft 365 tenant boundary | Long-running tasks keep intermediate data and hand off between agents |

## What it understands

| Source | What Work IQ can ground on | Note |
|---|---|---|
| <img src="./assets/icons/m365-mail.svg" width="20" alt=""/> Mail | Email messages the user can access | Permission-trimmed to the signed-in user |
| <img src="./assets/icons/m365-calendar.svg" width="20" alt=""/> Meetings and calendar | Events, and meeting content | Real-time meeting context was announced as generally available at Ignite 2026 |
| <img src="./assets/icons/m365-files.svg" width="20" alt=""/> Files and sites | Documents and sites | Includes SharePoint content the user can open |
| <img src="./assets/icons/m365-audience.svg" width="20" alt=""/> Chats | Teams messages | Chat messages are capped at 10 per call |
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> People | People information and collaboration context | Available to agents through the Work IQ tools |
| <img src="./assets/icons/dataverse.svg" width="20" alt=""/> Business and workflow data | Dynamics 365 and Power Platform context | Business Applications in Work IQ |
| <img src="./assets/icons/toolbox.svg" width="20" alt=""/> Connected enterprise systems | Data from Copilot Connectors | Admin controls for connectors also apply |

## Ways to reach it

| Surface | What it is | Status |
|---|---|---|
| **MCP server** | Tools such as `ask`, `fetch`, `get_schema`, `search_paths`, `retrieve` and entity actions ([MCP overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/mcp/overview)) | `retrieve` ![Preview](./assets/badges/preview.svg) per its reference page; check `tools/list` for your tenant |
| **A2A** | Agent-to-agent endpoint, versions 1.0 and 0.3, synchronous and streaming ([A2A overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/a2a/overview)) | The page does not label release maturity |
| **REST** | Multiturn conversations with Copilot; text only, cannot perform actions; enterprise and web grounding on by default ([REST overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/rest/overview)) | The page does not label release maturity |
| **CLI** | Terminal queries and a local MCP mode ([CLI](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/cli)) | ![GA](./assets/badges/ga.svg) per the page |
| **Copilot Studio** | Work IQ tool for agents built with the Microsoft Copilot harness ([guide](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-work-iq)) | ![GA](./assets/badges/ga.svg); individual workloads can be preview |
| **Foundry Agent Service** | Standard MCP path, plus a built-in `work_iq_preview` tool that uses A2A ([Foundry guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/work-iq)) | MCP path ![GA](./assets/badges/ga.svg); built-in tool ![Preview](./assets/badges/preview.svg) |
| **Copilot Cowork** | Business apps plugin, installed by an admin | ![Preview](./assets/badges/preview.svg) |
| **Foundry IQ knowledge source** | A remote source inside a knowledge base | ![Preview](./assets/badges/preview.svg) |

> [!WARNING]
> The Ignite 2026 announcement lists Work IQ `retrieve` and Business Applications in Work IQ as generally available, while the `retrieve` reference page (updated 2026-11-20) still says "available in public preview" and the Business Applications page lists Dynamics 365 ERP as preview. Confirm the status of the exact tool you will show.

## Identity, permissions and governance

| Control | What the documentation says |
|---|---|
| Authentication | Delegated Microsoft Entra sign-in; on-behalf-of is supported; "Application-only authentication isn't supported" ([API overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/api-overview)) |
| Scope of access | "Actions are user scoped": every request runs as a specific user and "only accesses what that user is allowed to see or do" |
| Policy | A Rego-based policy engine evaluates resource paths, request methods, user identity and data content on every request |
| Audit | Every tool invocation is logged and evaluated, enabling auditability, usage analytics and rate limiting |
| Admin | Enablement and consent are required; `WorkIQAgent.Ask` can include read and write access ([permissions](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/permissions)) |
| Boundary | REST describes processing within the Microsoft 365 trust boundary; the Foundry guide warns data might be processed outside the Azure compliance boundary |

> [!IMPORTANT]
> Two layers of control are easy to confuse: the Copilot Studio page says write operations are on by default, while the MCP policy documentation says mutation is blocked by default. They are different control layers, so check the effective policy for your tenant before you show an action.

## Licensing and billing

| Scenario | What applies |
|---|---|
| Direct Work IQ API access | Described as "independent of Microsoft 365 Copilot licensing" and available through usage-based billing |
| Microsoft 365 Copilot licensed users | Work IQ is available in all Microsoft 365 Copilot experiences and agents; custom and third-party agents are billed by usage |
| Users without a Copilot license | Billed by usage |
| `retrieve` | Requires usage-based billing for Copilot Credits and a spending policy that covers the calling users |
| CLI | Requires consent, billing and EULA acceptance, and Node.js 18 or later |

Usage consumes Copilot Credits shared with other eligible services, and cost is managed in the Microsoft 365 admin center ([Work IQ overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/)). Pricing changes often, so link to the current page instead of quoting numbers.

## Work IQ and Microsoft Graph

| Criteria | Microsoft Graph APIs | Work IQ |
|---|---|---|
| Positioning | A gateway to data and intelligence in Microsoft 365 | An agent-ready layer: chat, context, tools and workspaces |
| Typical use | Exact-record reads and writes with a fixed schema | Grounding, tools and governance for agents, with runtime schema discovery |
| Relationship | The MCP server's Microsoft 365 resource paths "map to Microsoft Graph endpoints" | Built for agents rather than as a replacement for every Graph call |
| Retrieval guidance | The migration guide keeps the Graph-based Copilot Retrieval API for a "REST-only or strictly fixed response schema" or legacy KQL | `retrieve` targets broader agent grounding |
| Billing | See the licensing of the specific Graph API | Usage-based, independent of Copilot licensing |
| **Recommendation** | **Use Graph for exact records or a fixed schema** | **Use Work IQ when an agent needs grounded context, tools and governance; they can coexist** |

Source: [retrieval migration guide](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/mcp/migrate-retrieval-api) and [MCP tool reference](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/mcp/tool-reference). The recommendation row is guidance from this pattern, not Microsoft guidance.

## Limits and pitfalls

| Limit or pitfall | Detail |
|---|---|
| Result sizes | MCP `fetch` returns 25 collection results by default and at most 100 |
| Retries | The MCP server "doesn't perform automatic retries"; inspect tool errors, including downstream 429 responses |
| `retrieve` content | Read `structuredContent["application/vnd.ms-workiq.retrieval"].results`; the `content` array can be empty. `results` replaces the older `markdown` and `retrievalHits` fields |
| Sources `retrieve` does not cover | Dataverse and Power BI are not currently supported as retrieval sources |
| Regions and clouds | A complete regional and sovereign-cloud matrix was not found; verify for your tenant |

<details><summary><b>Why a search miss is not proof of denied access</b></summary>

Work IQ trims results to the signed-in user. An empty result can mean nothing matched, the user cannot see the content, or the caller is not covered by a spending policy. Check admin consent, the spending policy and the user's own access before you conclude that the feature is broken. [05 - Troubleshooting](./05-troubleshooting.md#work-iq-returns-nothing) walks through the order.

</details>

> [!TIP]
> Official samples: [microsoft/work-iq-samples](https://github.com/microsoft/work-iq-samples) (including an interactive A2A sample) and the Work IQ episodes in the [Microsoft IQ Series](https://github.com/microsoft/iq-series).

## Try it live

Work IQ answers only for a signed-in user, so a live segment needs more than a deployment. The one-command script prepares the parts a script can reach; the billing plan and the emails are yours. The live app then calls the same `ask` tool that Microsoft's sample notebooks use, as you, and shows what it returned next to the other three IQs.

| | Step | Where |
|---|---|---|
| <img src="./assets/icons/app-registrations.svg" width="24" alt=""/> | Create the Work IQ app, add billing, sign in and send the three seed emails | [13 - Set up Work IQ](./13-live-deployment.md#set-up-work-iq) |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | Ask all four IQs one question and read each lane's evidence | [14 - The live app](./14-live-app.md) |
| <img src="./assets/icons/policy.svg" width="24" alt=""/> | Prove the lane answers | `./scripts/live/live-demo.ps1 -Action Test -Only work -RequireWorkIQ` |

> [!NOTE]
> **Status on 2026-12-22.** The Work IQ app and its tenant-wide consent were created in the test tenant. With a billing path, a sign-in and the three seed emails in place, `-Action Test -RequireWorkIQ` passed both Work IQ checks: the gateway listed its tools, including `ask`, and Work IQ answered the question about the seed emails. Later the same day Work IQ's credits ran out and the live app's lane said **Blocked**, so check the allowance before you present ([13 - Work IQ credits](./13-live-deployment.md#work-iq-credits)). The explainer above comes from Microsoft Learn, read on 2026-12-18; the live results are in [04 - Testing](./04-testing.md#live-validation).

---

Next: [07 - Fabric IQ](./07-fabric-iq.md) →

*Last updated: 2026-12-22*
