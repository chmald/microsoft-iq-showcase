[README](../README.md) › [Documentation map](../README.md#documentation-map) › 01 Architecture

# 01 - Architecture: how Microsoft IQ fits together

<p>
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/copilot.svg" width="40" alt="Microsoft 365 Copilot"/>&nbsp;
<img src="./assets/icons/foundry-agent-service.svg" width="40" alt="Foundry Agent Service"/>&nbsp;
<img src="./assets/icons/entra-id.svg" width="40" alt="Microsoft Entra ID"/>&nbsp;
<img src="./assets/icons/agent-365.svg" width="40" alt="Agent 365"/>
</p>

![Work IQ](./assets/badges/work-iq.svg) ![Fabric IQ](./assets/badges/fabric-iq.svg) ![Foundry IQ](./assets/badges/foundry-iq.svg) ![Web IQ](./assets/badges/web-iq.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

This page explains what Microsoft IQ is, the four capabilities it brings together, how agents reach them, and the two documented ways to combine them. It is written to be forwarded on its own, so no repository context is needed. Product facts come from public Microsoft Learn pages and Microsoft announcements and were checked on 2026-12-18. Statuses move quickly, so every claim links to its source.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="24" alt=""/> | What Microsoft IQ is | Microsoft describes it as "a unified intelligence layer for enterprise AI": every agent and Copilot interaction grounded in a shared, continuously evolving understanding of the organization ([Learn hub](https://learn.microsoft.com/en-us/microsoft-iq/)). |
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | The four capabilities | Work IQ (how people work), Fabric IQ (live business state), Foundry IQ (curated knowledge), Web IQ (the outside world). |
| <img src="./assets/icons/code.svg" width="24" alt=""/> | How agents reach them | MCP, A2A, REST, SDKs and a CLI, depending on the IQ. Statuses differ per path. |
| <img src="./assets/icons/foundry-iq.svg" width="24" alt=""/> | Two ways to combine | The agent fans out to each IQ, or one Foundry IQ knowledge base federates several sources. |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Identity | The signed-in person's identity should travel with each request. Each IQ trims differently, and Foundry IQ needs explicit setup. |
| <img src="./assets/icons/agent-365.svg" width="24" alt=""/> | Governance | Agent 365 is the control plane for agents; Microsoft Entra ID and Microsoft Purview govern identity and labels. |

## What Microsoft IQ is

Microsoft describes Microsoft IQ as "a unified intelligence layer for enterprise AI—one where every agent and Copilot interaction is grounded in a shared, continuously evolving understanding of the organization" ([Microsoft IQ documentation](https://learn.microsoft.com/en-us/microsoft-iq/)). At Ignite 2026 the same idea was framed as an enterprise context management platform that "brings together Work IQ, Fabric IQ, Foundry IQ, and Web IQ, in addition to more than 350 third-party connectors" ([announcement](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)).

| Event | When | What Microsoft said |
|---|---|---|
| Ignite 2025 | November 2025 | Fabric IQ and Foundry IQ introduced (![Preview](./assets/badges/preview.svg)); Microsoft Agent Factory described as a program that brings Work IQ, Fabric IQ and Foundry IQ together ([blog](https://azure.microsoft.com/en-us/blog/azure-at-microsoft-ignite-2025-all-the-intelligent-cloud-news-explained/)). |
| Build 2026 | 2026-06-02 | Microsoft IQ "brings together four interconnected capabilities"; Web IQ announced ([blog](https://azure.microsoft.com/en-us/blog/microsoft-build-2026-building-agentic-apps-with-microsoft-fabric-and-microsoft-databases/)). |
| Ignite 2026 | 2026-11-17 | "Today, we are announcing Microsoft IQ, the enterprise context management platform"; Web IQ available to every Azure customer ([announcement](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)). |

> [!NOTE]
> Count the IQs as four. The hub, the Build and Ignite 2026 posts and the [Fabric IQ overview](https://learn.microsoft.com/en-us/fabric/iq/overview) all list four, while the [Foundry IQ concept page](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq) (updated 2026-11-17) still says "three IQ workloads". Older pages also say "GitHub Copilot harness" for what is now the Microsoft Copilot harness.

> [!IMPORTANT]
> Microsoft IQ is the context layer, not the agent governance product. [Agent 365](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) is described as a centralized control plane for agents, and Microsoft Agent Factory is a program for building agents. Keep the three names apart when you present.

## Reference architecture

[![Microsoft IQ reference architecture](./assets/microsoft-iq-showcase-architecture.png)](./assets/microsoft-iq-showcase-architecture.png)

<sub>Editable source: [`assets/microsoft-iq-showcase-architecture.drawio`](./assets/microsoft-iq-showcase-architecture.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Component | Tier | Role |
|---|---|---|
| <img src="./assets/icons/users.svg" width="20" alt=""/> **Employees and teams** | People | Ask questions in the tools they already use. |
| <img src="./assets/icons/copilot.svg" width="20" alt=""/> **Microsoft 365 Copilot** | Agents and Copilots | Work IQ is available in Microsoft 365 Copilot experiences for licensed users ([Work IQ overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/)). |
| <img src="./assets/icons/copilot.svg" width="20" alt=""/> **Copilot Cowork** | Agents and Copilots | Plugins bring in Work IQ business apps (![Preview](./assets/badges/preview.svg)) and Fabric IQ reports and semantic models (![GA](./assets/badges/ga.svg)). |
| <img src="./assets/icons/copilot-studio.svg" width="20" alt=""/> **Copilot Studio agents** | Agents and Copilots | Add Work IQ (![GA](./assets/badges/ga.svg)), Fabric IQ (![Preview](./assets/badges/preview.svg)) and Foundry IQ (![Preview](./assets/badges/preview.svg)) ([what's new](https://learn.microsoft.com/en-us/microsoft-copilot-studio/whats-new)). |
| <img src="./assets/icons/foundry-agent-service.svg" width="20" alt=""/> **Foundry Agent Service** | Agents and Copilots | Hosts agents that call Work IQ over MCP, a Foundry IQ knowledge base and the Web Search tool. |
| <img src="./assets/icons/code.svg" width="20" alt=""/> **Custom agents and apps** | Agents and Copilots | Any framework; reach the IQs over MCP, A2A, REST or SDKs. |
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | Microsoft IQ | Context on how people work: people, collaboration and workflows. |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | Microsoft IQ | The live state of the business: entities, relationships, properties, actions and rules. |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | Microsoft IQ | Curated institutional knowledge: policies, authoritative documents and reusable knowledge bases. |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | Microsoft IQ | Fresh, real-world intelligence from across the web, returned as ranked, citation-ready context. |
| <img src="./assets/icons/m365-files.svg" width="20" alt=""/> **Microsoft 365 signals** | Grounding | Mail, meetings, files, chats and people, plus business and connected data. |
| <img src="./assets/icons/onelake.svg" width="20" alt=""/> **OneLake and semantic models** | Grounding | The data foundation Fabric IQ builds on. |
| <img src="./assets/icons/ai-search.svg" width="20" alt=""/> **Knowledge sources** | Grounding | Indexed and remote sources behind a Foundry IQ knowledge base. |
| <img src="./assets/icons/entra-id.svg" width="20" alt=""/> **Microsoft Entra ID** | Identity and governance | Sign-in and delegated access; the user's identity travels with the request. |
| <img src="./assets/icons/purview.svg" width="20" alt=""/> **Microsoft Purview** | Identity and governance | Sensitivity labels that the IQs and connectors honor. |
| <img src="./assets/icons/agent-365.svg" width="20" alt=""/> **Agent 365** | Identity and governance | Centralized control plane for agents. |

## The four IQs side by side

[![The four IQs at a glance](./assets/iq-at-a-glance.png)](./assets/iq-at-a-glance.png)

<sub>Editable source: [`assets/iq-at-a-glance.drawio`](./assets/iq-at-a-glance.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| When your agent needs to know... | Use | Typical evidence |
|---|---|---|
| What the team already discussed, decided or shared | Work IQ | A mail thread, a meeting decision, a shared file, the right person to ask |
| What is true in the business right now | Fabric IQ | Live entity state, a metric, a rule defined in business language |
| What the organization has written down | Foundry IQ | A policy paragraph or contract clause with a citation |
| What is happening outside the company | Web IQ | A news item or place result with a timestamp and provenance |

Deep dives: [Work IQ](./06-work-iq.md), [Fabric IQ](./07-fabric-iq.md), [Foundry IQ](./08-foundry-iq.md), [Web IQ](./09-web-iq.md).

## Request path

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/users.svg" width="28" alt=""/> | A person asks a question in an agent surface (Copilot, a Copilot Studio agent, a Foundry agent or your own app). | ☐ The agent knows who is asking |
| **2** | <img src="./assets/icons/copilot.svg" width="28" alt=""/> | The agent plans which kinds of context it needs. | ☐ Each sub-question maps to one IQ |
| **3** | <img src="./assets/icons/code.svg" width="28" alt=""/> | The agent calls the IQs over MCP, A2A, REST or SDKs, or calls one Foundry IQ knowledge base that queries several sources. | ☐ The user's identity is passed along |
| **4** | <img src="./assets/icons/entra-id.svg" width="28" alt=""/> | Each IQ applies its own trimming: user-scoped for Work IQ, source security for Fabric data agents, configured ACLs plus the user token for Foundry IQ (see [trust boundaries](#trust-boundaries)). | ☐ A user who should not see an item does not see it |
| **5** | <img src="./assets/icons/file.svg" width="28" alt=""/> | The agent combines the evidence and cites its sources. | ☐ Every statement has a citation |
| **6** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | A person approves any action. | ☐ Actions are gated, not automatic |

## Two ways to combine the IQs

[![Two ways to combine the IQs](./assets/composition-patterns.png)](./assets/composition-patterns.png)

<sub>Editable source: [`assets/composition-patterns.drawio`](./assets/composition-patterns.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Criteria | A. The agent fans out | B. One Foundry IQ knowledge base |
|---|---|---|
| Who plans | Your agent | Agentic retrieval (model-assisted at low or medium effort) |
| Endpoints your agent calls | One per IQ | One knowledge base |
| Sources reached | Everything each IQ exposes, including actions | Indexed content plus remote sources: Work IQ, Fabric ontology, Fabric data agent, Web, MCP server |
| Status today | Per path; see the [matrix](./10-working-together.md#where-each-iq-is-documented-to-work) | Core mixed; Work IQ, Fabric and MCP sources are ![Preview](./assets/badges/preview.svg) |
| **Recommendation** | **Start here for full capability on generally available paths** | **Add when you want one retrieval endpoint and accept preview sources** |

> [!TIP]
> The recommendation row is guidance from this pattern, not Microsoft guidance. Both patterns can coexist: an agent can call a knowledge base and a Fabric data agent directly in the same turn. [10 - Working together](./10-working-together.md) has the detail.

## Trust boundaries

[![Identity and trust flow](./assets/identity-and-trust-flow.png)](./assets/identity-and-trust-flow.png)

<sub>Editable source: [`assets/identity-and-trust-flow.drawio`](./assets/identity-and-trust-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| IQ | Identity model | What trims results | Logging and boundary notes |
|---|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | Delegated Entra sign-in; application-only access is not supported | Every request runs as a specific user and sees only what that user can see | Every tool invocation is logged; REST describes processing inside the Microsoft 365 trust boundary |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | Data agents run as the requesting user; operations agents use their creator's delegated permissions | Source row, object and column security still apply; ontology sharing grants read access only | Copilot Chat and Cowork inherit the most restrictive sensitivity label |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | Entra passthrough; the end-user identity must be passed with the request | Document ACLs must be supported and configured; they "aren't automatically honored" | Indexed Purview label enforcement is ![Preview](./assets/badges/preview.svg); remote SharePoint enforces through Microsoft 365 |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | API key or an Entra app bound to an AppID | Public web content; a named scope filters only Web and News results, not other answer types ([MCP guide](https://learn.microsoft.com/en-us/web-iq/integrations/mcp)) | API requests are logged; no Private Link; no EU Data Boundary commitment |

> [!WARNING]
> Web IQ is outside many compliance assumptions: the [FAQ](https://learn.microsoft.com/en-us/web-iq/resources/faq) states that requests are logged by default, that it makes no regional-residency commitment and that it is excluded from the Products and Services Data Protection Addendum. Check the FAQ before you describe Web IQ as compliant for a regulated workload.

> [!IMPORTANT]
> Design principle of this pattern: the goal is that the agent never sees more than the person could. It is a design rule, not a product guarantee. Verify the identity path for each IQ you wire up, especially Foundry IQ, where the end-user identity must be passed through explicitly.

## Locked decisions

| ID | Decision | Rationale |
|---|---|---|
| D1 | Ship a docs-first pattern whose default path provisions nothing | The IQs are managed services in different products and tenants, each with first-party quickstarts; the value of this pattern is the shared picture. The offline click-through needs no tenant. A live path is optional and is described by D9 to D13. |
| D2 | Treat Microsoft IQ as four capabilities | The hub, Build and Ignite 2026 posts and the Fabric IQ page agree; one concept page still says three. |
| D3 | Quote status per access path, with the page date | The same IQ can be generally available on one path and still evolving on another. |
| D4 | Present two composition patterns | Learn documents both an agent that calls each IQ and a Foundry IQ knowledge base with remote sources. |
| D5 | Use one illustrative scenario for the story, built from Microsoft's public sample data | A single question that needs all four kinds of context makes the differences obvious, and the data describes a fictional retailer, so nothing real is shown. |
| D6 | One fixed colour per IQ everywhere | Blue Work IQ, teal Fabric IQ, purple Foundry IQ, red Web IQ (external) keep diagrams, badges and the click-through consistent. |
| D7 | Ship an offline click-through as the default demo | It needs no tenant, no network and no licences, so it can be rehearsed anywhere. |
| D8 | Keep Fabric rules claims conservative | Ontology rules are natural-language definitions; the ontology "doesn't run the rule against data or execute actions" ([rules](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-use-rules)). |
| D9 | Deploy Microsoft's sample data from pinned commits instead of shipping a copy or a fork | Microsoft maintains the sample data and the deployment templates, so a copy here would drift. Pinning two public repositories to full commit SHAs keeps a deployment reproducible. See [13](./13-live-deployment.md). |
| D10 | Put both sample repositories into one environment | One Foundry project, one Azure AI Search service with two knowledge bases and one Fabric workspace are enough for all four lanes. Deploying each repository separately would duplicate the Search service, the models and the project, and double the cost. |
| D11 | The live script trusts the Azure Developer CLI (azd) and nothing else for identity | Both samples authenticate through azd. The Azure CLI keeps one ambient account that changes whenever you sign in elsewhere, so the script requests every token for the target tenant and rejects a token for any other tenant. |
| D12 | Ship no infrastructure-as-code of our own for the live path | Microsoft's templates are the source of truth. This pattern adds a preflight, a pin, one entry point, a seeding step for the second sample and a smoke test, and nothing that would fork or hide Microsoft's Bicep. |
| D13 | Test the live data against a file of expected facts | The click-through story, the docs and the live sample data must agree. `expectations.json` states the facts (for example "Tacoma 106") and a test fails if the story or the live answers drift from them. On 2026-12-18 the live lakehouse returned them exactly ([04](./04-testing.md#live-validation)). |

## Adapting this pattern to another domain

Retargeting the story is a configuration change: edit `samples/click-through/scenario.js` and keep the shared engine, styles and docs structure as they are.

| Block in `scenario.js` | What to change | What stays fixed |
|---|---|---|
| `meta` | Title, company, persona, data notice | The idea that all data is labelled illustrative |
| `question` and `plan` | The business question and one sub-question per IQ | Exactly four IQs |
| `evidence` | Evidence cards, the entity graph, rule, facts and action | The shape of each evidence item and citation ids |
| `answer` | Summary, cited points and gated actions | Human approval before any action |
| `guard` | The list of domain words the shared code must never contain | The reusability guard test |

| Example domain | Work IQ | Fabric IQ | Foundry IQ | Web IQ |
|---|---|---|---|---|
| New-hire onboarding delays | The hiring thread and the onboarding review | Hire, role, equipment order and start-date entities | Onboarding policy and equipment standards | Public holiday and shipping-delay news |
| Appointment no-shows | Scheduling team discussions | Appointment, clinic and patient-cohort entities (de-identified) | Scheduling and reminder policy | Local weather and transit alerts |
| Loan processing delays | Underwriter and ops conversations | Application, document and queue entities | Lending policy and procedures | Rate news and regulatory notices |

Add domain-specific fields only when a new kind of evidence needs one (for example a map location); put them in the scenario and extend the engine generically, never with domain words.

## What is intentionally left out

| Topic | Why |
|---|---|
| Pricing numbers | They change; each deep dive links to the current pricing or billing page. |
| Tenant-level settings | Fabric tenant settings, Work IQ enablement and admin consent belong to your administrators. The live script checks what it can and reports the rest, but never changes tenant settings. |
| Our own deployment templates | See D12: Microsoft's templates are the source of truth, and [13](./13-live-deployment.md) pins and runs them. |
| Third-party connectors | Ignite 2026 mentions more than 350; this pattern shows the four IQs. |
| Agent 365 configuration | It is a governance product, referenced here only to place it relative to Microsoft IQ. |
| Production hardening | Several paths are previews with no SLA. |

---

Next: [02 - Prerequisites](./02-prerequisites.md) →

*Last updated: 2026-12-18*
