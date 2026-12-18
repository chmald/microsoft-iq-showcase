[README](../README.md) › [Documentation map](../README.md#documentation-map) › 05 Troubleshooting

# 05 - Troubleshooting: which part is silent?

<p>
<img src="./assets/icons/alerts.svg" width="40" alt="Troubleshooting"/>&nbsp;
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/file.svg" width="40" alt="Click-through page"/>
</p>

![Static only](./assets/badges/static-only.svg) ![Synthetic](./assets/badges/synthetic.svg)

This page helps you work out why an IQ returned nothing, returned too little, or returned the wrong thing, and why the click-through page might not load. It leads with a triage table, then one section per IQ with the order in which to check. Most "silent" results are permission trimming, missing billing, or the wrong access path, not a broken product.

## Quick triage

| Symptom | Where | Likely cause | First fix |
|---|---|---|---|
| An agent answers without any Work IQ evidence | <img src="./assets/icons/m365-people.svg" width="24" alt="Work IQ"/> | Application-only token, missing consent, missing billing or spending policy, or the user cannot see the content | [Work IQ returns nothing](#work-iq-returns-nothing) |
| The Fabric IQ tool cannot see an ontology | <img src="./assets/icons/fabric.svg" width="24" alt="Fabric IQ"/> | The generally available Fabric IQ MCP only reads Power BI reports and models | [Fabric IQ cannot see the ontology](#fabric-iq-cannot-see-the-ontology) |
| Foundry IQ results have no citation links | <img src="./assets/icons/foundry-iq.svg" width="24" alt="Foundry IQ"/> | The source is remote, so it returns no service-generated citation URLs (the Web source returns cited summaries instead) | [Foundry IQ answers are thin, unfiltered or uncited](#foundry-iq-answers-are-thin-unfiltered-or-uncited) |
| Foundry IQ shows content a user should not see | <img src="./assets/icons/foundry-iq.svg" width="24" alt="Foundry IQ"/> | ACLs are not configured or the user token is not passed | Same section |
| Web IQ returns an authorization error | <img src="./assets/icons/web-globe.svg" width="24" alt="Web IQ"/> | The AppID, key or bound Entra app is wrong, or the subscription is not paid | [Web IQ calls fail](#web-iq-calls-fail) |
| The click-through page is blank or has no icons | <img src="./assets/icons/file.svg" width="24" alt="Click-through page"/> | Opened outside the project folder, or scripts are blocked | [The click-through page is blank](#the-click-through-page-is-blank) |

## Troubleshooting decision tree

[![Troubleshooting decision tree](./assets/troubleshooting-decision-tree.png)](./assets/troubleshooting-decision-tree.png)

<sub>Editable source: [`assets/troubleshooting-decision-tree.drawio`](./assets/troubleshooting-decision-tree.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

## Work IQ returns nothing

Check in this order. Each step removes one whole class of cause.

| Check | Why it matters | Fix |
|---|---|---|
| Is the caller a signed-in user (delegated)? | Application-only authentication is not supported; on-behalf-of is | Use a delegated user token |
| Has an admin enabled and consented? | Enablement and consent are required | Ask a tenant admin; see the [permissions page](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/permissions) |
| Do billing and a spending policy cover the caller? | `retrieve` needs usage-based billing for Copilot Credits and a spending policy | Set both up in the Microsoft 365 admin center |
| Is `retrieve` listed for your tenant? | Availability is checked with `tools/list` | Call `tools/list` and read the tool list the server returns |
| Can that user open the content in Microsoft 365? | Results follow the user's access | Test with the item itself, then with another user |
| Did the call hit a limit? | `fetch` returns 25 results by default (100 maximum), chat messages are capped at 10, and the server does not retry automatically | Inspect the tool error, including downstream 429 responses, and retry yourself |

> [!TIP]
> An empty `results` array means no results were returned. Read `structuredContent["application/vnd.ms-workiq.retrieval"].results`; the `content` array can be empty even when results exist.

## Fabric IQ cannot see the ontology

| Check | Why it matters | Fix |
|---|---|---|
| Which path are you using? | The generally available Fabric IQ MCP "doesn't currently support Fabric ontologies or data agents" | Use the Ontology MCP, a data agent, or a Foundry or Copilot Studio ontology connector, all of which are ![Preview](./assets/badges/preview.svg) |
| Is the capacity paid F2 or higher (or P1 and above)? | Ontology MCP and data agents need it; operations agents do not support trial capacity | Move the workspace to a paid capacity |
| Are the tenant settings on? | "Users can create Fabric items" and "Users can create ontology (preview) items" | Ask a Fabric admin |
| Do you have Read and Build on the semantic model? | Needed to generate and query an ontology from it | Ask the model owner |
| Is the data agent published? | Microsoft 365 agents need an explicitly published agent | Publish it and share it |
| Which ontology experience is this? | The old experience retires on 2027-01-31 | Check the ontology overview for your tenant |

> [!CAUTION]
> The ontology and data-agent guide mentions a known issue with ontologies that use semantic models for binding. Re-check it on the current page before you rely on that combination.

## Foundry IQ answers are thin, unfiltered or uncited

| Symptom | Likely cause | Fix |
|---|---|---|
| No citation URLs | Remote knowledge sources have no backing index | Use an indexed source when you need citation links |
| Content a user should not see | ACLs "aren't automatically honored"; a missing user token can return unfiltered results | Configure ACLs for a supported source and pass the end user's identity on every request |
| HTTP 402 on retrieval | The free monthly token allowance is used up | Wait for the allowance to reset or switch an eligible service to Standard |
| No results at all | Region, semantic configuration or role assignment | Confirm a supported region, the semantic configuration on indexed sources, and the roles for create and retrieve |
| Model errors | Managed-identity model access needs Basic tier or higher | Check the tier and the model-access roles |

## Web IQ calls fail

| Symptom | Likely cause | Fix |
|---|---|---|
| Authorization error | The AppID, API key or bound Entra application is wrong | Check the AppID, send the key in the `x-apikey` header, or bind the app's client ID to the AppID |
| The subscription cannot create or use the resource | Web IQ requires a paid Azure subscription and Azure credits do not work | Use a paid subscription and confirm eligibility |
| Throttled | The default limit is 15 queries per second per AppID | Slow down, or ask for a higher limit for the AppID |
| A tool is missing from the MCP list | MCP tools are scoped to your account's allowed services | Request access to the additional tools |
| Unexpected results | A named scope filters only Web and News results, not other answer types | Review the scope collection assigned to the billing account and which answer types you are calling |

## The click-through page is blank

| Symptom | Likely cause | Fix |
|---|---|---|
| Blank page | JavaScript is disabled or blocked | Enable scripts; the page renders from `scenario.js` |
| No icons | The page was opened outside the project folder, so `../../docs/assets/icons` does not resolve | Open `samples/click-through/index.html` where it lives, or serve the repository root locally ([03](./03-run-the-demo.md)) |
| Wrong step on load | A `#step=` value in the address | Remove it or set the step you want |

## Diagnostic order

<details><summary><b>Check in this order for any IQ</b></summary>

1. Who is the caller? Delegated user, application or agent identity.
2. Is the path the one you think it is? Names are similar across GA and preview paths.
3. Is billing or a licence involved? Work IQ retrieval, Fabric Copilot integrations, Foundry token allowances and Web IQ all depend on it.
4. Can the person see the content directly? Trimming explains most empty results.
5. What does the status line on the documentation page say today?

</details>

## When to escalate

| Situation | Where to go |
|---|---|
| A documented path does not behave as written | The page's feedback link, and the product's support channel for your tenant |
| A sample does not run | The issues of the sample repository: [Work IQ samples](https://github.com/microsoft/work-iq-samples), [Web IQ samples](https://github.com/microsoft/webiq-samples), [IQ Deep Dive](https://github.com/microsoft/iqdeepdive) |
| A doc in this pattern is wrong | Fix the doc, keep the source link and update the page date |

---

Next: [06 - Work IQ](./06-work-iq.md) →

*Last updated: 2026-12-18*
