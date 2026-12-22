[README](../README.md) › [Documentation map](../README.md#documentation-map) › 09 Web IQ

# 09 - Web IQ: fresh, citation-ready context from the web

<p>
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/subscription.svg" width="40" alt="Azure subscription"/>&nbsp;
<img src="./assets/icons/app-registrations.svg" width="40" alt="Entra app registration"/>&nbsp;
<img src="./assets/icons/foundry-agent-service.svg" width="40" alt="Foundry Agent Service"/>&nbsp;
<img src="./assets/icons/toolbox.svg" width="40" alt="MCP and SDKs"/>&nbsp;
<img src="./assets/icons/policy.svg" width="40" alt="Scopes"/>
</p>

![Web IQ](./assets/badges/web-iq.svg) ![GA](./assets/badges/ga.svg) ![Private preview](./assets/badges/private-preview.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

Web IQ gives agents fresh, real-world intelligence from across the web as ranked, citation-ready context. It returns evidence, not an answer: your model writes the answer. This page covers what it returns, the APIs and their status, the Azure resource and identity model, how to integrate it, how it relates to the web tools in Foundry, and the privacy boundaries you should state out loud. Facts were read from Microsoft Learn on 2026-12-18.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/web-globe.svg" width="24" alt=""/> | What it is | Microsoft calls it "a suite of AI-native APIs that gives applications access to fresh, real-world intelligence from across the web" ([overview](https://learn.microsoft.com/en-us/web-iq/overview)). |
| <img src="./assets/icons/file.svg" width="24" alt=""/> | What it returns | Ranked JSON with titles, URLs, snippets, timestamps and provenance, ready for a model's context window. |
| <img src="./assets/icons/toolbox.svg" width="24" alt=""/> | How you reach it | REST, MCP (JSON-RPC 2.0) or an SDK. |
| <img src="./assets/icons/subscription.svg" width="24" alt=""/> | What it needs | A paid Azure subscription; Azure credits do not work. |
| <img src="./assets/icons/alerts.svg" width="24" alt=""/> | What to state | Requests are logged; there is no Private Link and no EU Data Boundary commitment. |

## What Web IQ is

[![Web IQ explained](./assets/web-iq-explained.png)](./assets/web-iq-explained.png)

<sub>Editable source: [`assets/web-iq-explained.drawio`](./assets/web-iq-explained.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Question | Answer from the documentation |
|---|---|
| What does it cover? | Web pages, news, images, video and places, with coverage across more than 100 languages and markets; it "combines the open web with licensed and specialized data sources" |
| What is the output? | "ranked, citation-ready context designed for direct use in a large language model's context window" |
| Does it write the answer? | No. It does not generate the final answer |
| How fresh is it? | The FAQ states there is "no single freshness guarantee across all content" |
| Is it tied to one model? | No. It is described as model-agnostic and MCP-native |

## The APIs

| API | What it does | Status |
|---|---|---|
| **Auto** and **Auto Advanced** | Select retrieval sources for a query and return ranked evidence with supporting citations | ![GA](./assets/badges/ga.svg) |
| **Web** | Search the web to discover and rank relevant pages | ![GA](./assets/badges/ga.svg) |
| **News** | Search news | ![GA](./assets/badges/ga.svg) |
| **Browse** | Extract query-focused passages from a known URL | ![GA](./assets/badges/ga.svg) |
| **Images** and **Videos** | Search images and video | ![GA](./assets/badges/ga.svg) |
| **Places** | Search places | ![GA](./assets/badges/ga.svg) |
| **Commerce** | Structured product data | ![Private preview](./assets/badges/private-preview.svg) |

Status is from the [pricing page](https://learn.microsoft.com/en-us/web-iq/resources/pricing) (updated 2026-12-18). Pricing is per call and changes, so this pattern does not quote numbers.

## Resource, AppID and identity

| Concept | What it is |
|---|---|
| **Web IQ resource** | The Azure resource in your subscription. Usage is metered and billed through it, but it is not in the request path: your application calls `api.microsoft.ai` directly |
| **Billing account** | Groups AppIDs, account-level management access and an assigned scope collection; its `billingAccountId` is not an Azure subscription ID |
| **AppID** | Your application's identity in Web IQ. It sets which APIs the app can call, its rate limit (15 queries per second by default), its API keys and the bound Entra application IDs |
| **Entra application (client) ID** | Your app registration, bound to an AppID so you can authenticate with Microsoft Entra tokens |
| **Scope** | A named set of site inclusion and exclusion rules, not an OAuth permission scope. Per the MCP guide, a named scope filters only Web and News results, not other answer types |

An agent identity works too: the FAQ says Managed Identity and AgentID are both Entra identities, and any Entra identity whose client ID is bound to your AppID is accepted.

## Ways to integrate

| Path | Detail |
|---|---|
| **REST** | `POST https://api.microsoft.ai/v3/search/web` with an `x-apikey` header and a JSON body such as `query`; the quickstart recommends `maxResults` 10, `contentFormat` `passage` and `maxLength` 3000 as a starting point ([quickstart](https://learn.microsoft.com/en-us/web-iq/get-started/quickstart)) |
| **MCP** | Endpoint `https://api.microsoft.ai/v3/mcp`; tools such as `auto` are scoped to your account's allowed services ([MCP guide](https://learn.microsoft.com/en-us/web-iq/integrations/mcp)) |
| **SDKs** | Clients for Python, TypeScript, Rust, Java and .NET are referenced in the quickstart |
| **Foundry** | The Web Search tool in Foundry is powered by Web IQ; see the next section |

<details><summary><b>Regional endpoints</b></summary>

If your application runs in China, call `https://api.microsoftol.com/v3` instead of `https://api.microsoft.ai/v3` ([quickstart](https://learn.microsoft.com/en-us/web-iq/get-started/quickstart)). For MCP, use `https://api.microsoftol.com/v3/mcp`; the `news` tool is not available there ([MCP guide](https://learn.microsoft.com/en-us/web-iq/integrations/mcp)).

</details>

## Web IQ in Foundry: two different paths

| Path | What it is | Provider per the docs | Notes |
|---|---|---|---|
| **Web Search tool** | An agent tool in Foundry | Web IQ powers general search | A generally available option; no separate Bing resource for general search ([tools overview](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/web-overview)) |
| **Grounding with Bing Search** | An agent tool for prompt agents | Web IQ is listed as the search provider | Requires a Grounding with Bing Search resource that you create; more parameters |
| **Foundry IQ Web knowledge source** | A remote source inside a Foundry IQ knowledge base | Microsoft Bing | Retrieved at query time; see [10 - Working together](./10-working-together.md#pattern-b-one-foundry-iq-knowledge-base) |

> [!IMPORTANT]
> The Web Search tool and the Foundry IQ Web knowledge source are different surfaces with different documented providers. Say which one you mean. The tools overview also states that connecting to Web IQ can incur costs and that data might be sent outside the Azure compliance boundary and be processed under the Web IQ terms.

## Privacy and compliance

| Topic | What the FAQ says |
|---|---|
| Logging | "API requests are logged" for operational purposes; limited Zero Query Logging is available on request |
| Network | The Web IQ resource is not in the request path, so Private Link, VNet integration and similar controls have nothing to attach to on the Web IQ side |
| Data protection | Web IQ is excluded from the Microsoft Products and Services Data Protection Addendum and makes no EU Data Boundary or regional-residency commitment |
| Identity | Entra identity integration is Azure-aligned; the network layer is not |

> [!WARNING]
> State these limits before anyone proposes Web IQ for a regulated workload. Read the [FAQ](https://learn.microsoft.com/en-us/web-iq/resources/faq) and the Web IQ terms of use, not this summary.

## Pitfalls

> [!CAUTION]
> Eligibility wording differs. The Ignite 2026 announcement says Web IQ is "now available to every Azure customer, with no waitlist", the pricing page lists the APIs as generally available, and the Web IQ site's [get-started page](https://webiq.microsoft.ai/documentation/) says it is "currently available in limited access to select enterprise customers". The [FAQ](https://learn.microsoft.com/en-us/web-iq/resources/faq) also says passages work for every application while the full-document formats need full document access. Confirm that your subscription can create the resource before you promise a live segment.

> [!NOTE]
> Do not confuse Web IQ with Bing grounding in general: the docs describe several routes (see above). The Web IQ engineering post, [Grounding at scale](https://commandline.microsoft.com/grounding-system-agentic-web-engineering-retrieval/), explains the retrieval design, and the [Web IQ samples](https://github.com/microsoft/webiq-samples) and the [Get started with Web IQ](https://learn.microsoft.com/en-us/training/modules/get-started-web-iq/) module show working code.

## Try it live

The Web IQ resource is something a script can create. The key is not: it comes from the Web IQ Developer Portal, which has no API. The live app keeps the key on its local server, calls `POST https://api.microsoft.ai/v3/search/news` (or `/search/web`) with the `x-apikey` header, and shows the ranked results as evidence that the answer can cite.

| | Step | Where |
|---|---|---|
| <img src="./assets/icons/subscription.svg" width="24" alt=""/> | Create the account | `./scripts/live/live-demo.ps1 -Action WebIqSetup` ([13](./13-live-deployment.md#set-up-web-iq)) |
| <img src="./assets/icons/web-globe.svg" width="24" alt=""/> | Connect it in the Web IQ Developer Portal and create an API key | `https://webiq.microsoft.ai/`, then Profile Management, Authentication |
| <img src="./assets/icons/policy.svg" width="24" alt=""/> | Check the key and save it | `./scripts/live/live-demo.ps1 -Action WebIqKey` |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | Ask all four IQs one question | [14 - The live app](./14-live-app.md) |

> [!NOTE]
> **Status on 2026-12-22.** The account was created in the test tenant, so Web IQ was enabled for that subscription. With a key from the portal, `-Action Test -RequireWebIQ` passed both Web IQ checks: a web search and a news search each returned three results, and every result carried a URL. The live app's story showed five dated news results as evidence for its answer. The explainer above comes from Microsoft Learn and the Web IQ site; the live results are in [04 - Testing](./04-testing.md#live-validation).

---

Next: [10 - Working together](./10-working-together.md) →

*Last updated: 2026-12-22*
