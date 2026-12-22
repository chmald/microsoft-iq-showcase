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

![Partly live-tested](./assets/badges/partly-live-tested.svg) ![Microsoft sample data](./assets/badges/sample-data.svg)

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
| `live-demo.ps1` stops, prints a Fabric traceback or says the Fabric items are incomplete | <img src="./assets/icons/dev-console.svg" width="24" alt="Live deployment script"/> | The wrong tenant, a Fabric step that fails right after it creates an item, or Fabric tenant settings | [Live deployment](#live-deployment) |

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

## Live deployment

Problems with `scripts/live/live-demo.ps1`, in the order you meet them. Each row was either seen while validating the deployment or follows from the sample's own documentation, and each fix is safe to repeat because every step is idempotent.

| Symptom | Likely cause | Fix |
|---|---|---|
| `Check` fails the `azd tenant` row | azd is signed in to another tenant, or not signed in. The Azure CLI does not matter here | `azd auth login --tenant-id <TENANT_ID>`, then `-Action Check` again |
| `Check` says the Azure CLI points at another tenant | Informational. The script never uses the Azure CLI | Nothing to do |
| `Quota` fails | No free quota for `gpt-5.4` or `text-embedding-3-large` in the region | Request quota, or set a different `location` and a new `environmentName` in `demo-ids.local.json` |
| `uv sync --locked` fails: the index is "no longer configured" | Your uv uses a package index other than `pypi.org`, such as a corporate proxy, so the sample's lock file does not match it | The script re-locks against your index with the same versions and continues. Nothing to do |
| A package such as `cryptography` fails to build on Windows on Arm | No native wheel exists for that package on that platform | The script asks uv for an x64 Python 3.13, which runs under emulation. Set `python` to override it |
| Provisioning looks stuck on the Search service | Creating an Azure AI Search service can take around ten minutes | Wait. The deployment output lists each resource as it completes |
| `ENABLE_FABRIC_ITEMS is true but neither FABRIC_CAPACITY_ID nor FABRIC_WORKSPACE_ID is set` | With an existing capacity, Microsoft's template writes an empty `FABRIC_CAPACITY_ID` back into the azd environment after provisioning | Fixed in the script: it creates the workspace itself and passes `FABRIC_WORKSPACE_ID`. If you ran the sample by hand, set `FABRIC_WORKSPACE_ID` instead |
| A traceback ending in `KeyError: 'status'` from `create-lakehouse.py` | A known issue in the pinned Fabric SDK: Fabric answered the create synchronously, and the SDK's callback expects a long-running-operation response. The item is created, then the step stops | The script reads the failed step and the missing identifiers from the output and retries the sample's steps, up to four passes. The next pass finds the item and continues |
| `Project not found` or `Subdomain does not map to a resource` from `create-toolbox-foundryiq.py` | Foundry answers 404 for the toolbox while a new project's data plane is not reachable yet. After one redeploy the update of the toolbox's default version failed with `Project not found` for about 35 minutes after the project was created and then cleared. In the next clean-room redeploy the version create failed with `Project not found` on the first pass, the update with `Subdomain does not map to a resource` on the second, and the third pass, about 30 minutes after the project was created, succeeded. That second redeploy deleted nothing in between, which points to time rather than to a deletion. The first deployment did not hit it, and the cause was not found | The demo is unaffected: only hosted agents use the toolbox, and this pattern does not deploy them. The script retries it with the other steps, and the last pass of a long deployment usually clears it. If it still fails, the script reports the step once, exits 2 and stops retrying. Re-run `-Action Deploy` later: it creates the version and sets it as the default once Foundry accepts it |
| "The Fabric items are still incomplete after 4 passes", or `Deploy` exits with code 2 | The ontology ![Preview](./assets/badges/preview.svg) needs a tenant setting that is off (`403 FeatureNotAvailable`, which Fabric marks as not retriable), or a step keeps failing | If the message names `FeatureNotAvailable`, ask a Fabric administrator to turn on **Users can create ontology (preview) items**, wait up to 15 minutes, check with `-Action Check -ProbeFabricIQ`, then re-run `-Action Deploy` ([13](./13-live-deployment.md#making-sure-the-fabric-iq-items-are-in-place)). Otherwise read the traceback above it, check that the capacity is running (`-Action Resume`) and that you are an administrator of the workspace |
| `Check -ProbeFabricIQ` shows `FAIL` for the ontology or the data agent, or `Deploy -RequireFabricIQ` stops before provisioning | Fabric refused to create the item (`403 FeatureNotAvailable`): the tenant setting is off, or has not taken effect yet. A change takes up to 15 minutes for the ontology and up to an hour for the data agent | Ask a Fabric administrator, wait, and run `-Action Check -ProbeFabricIQ` until it passes. Then run `-Action Deploy`. The row names the setting |
| `Check -ProbeFabricIQ` shows `WARN` with "could not be checked" | Fabric answered something other than success or `FeatureNotAvailable`, and the row shows what: for example `400 InvalidInput` for a name it rejects, or `409` because an earlier probe item was left behind | Read the row. Delete a leftover item whose name starts with `ZzProbe` in the workspace, and probe again |
| The sample's hook printed errors but `azd provision` reported success | The sample's post-provision hook continues after a failed step | The script reads the failed steps from the output and verifies the Fabric identifiers instead of trusting the exit code. Do the same if you run the sample by hand |
| `Test` reports `FOUNDRY-*` failures with 401 or 403 | Role assignments for your user have not propagated yet, or the wrong identity is signed in | Wait a few minutes and re-run `-Action Test`. Confirm the `azd tenant` row of `Check` |
| `Test` reports a Search api-version error | The pinned sample's knowledge base api-version has been retired | Pass `--kb-api-version` with a newer version from the [Search REST version list](https://learn.microsoft.com/en-us/rest/api/searchservice/search-service-api-versions), or move the pin in `upstream.lock.json` |
| `Test` skips the Fabric checks | The Fabric capacity is paused (the rows say "the Fabric capacity is not running"), or `FABRIC_ONTOLOGY_MCP_URL` or `FABRIC_DATA_AGENT_MCP_URL` is not set (the rows say so) | `-Action Resume` and run `-Action Test` again, or deploy with Fabric enabled. Add `-RequireFabricIQ` when a skipped check should count as a failure |
| `Test -RequireFabricIQ` fails with "required (--require-fabric-iq) but not verified" | The check could not run: the capacity is paused, or the ontology or data agent was never created | The rest of the row says which. Resume the capacity, or fix the tenant setting and re-run `-Action Deploy` |
| `FABRIC-LH-1` fails with `missing:` and some of the table names, right after `-Action Resume` | For a while after a capacity resumes, Fabric lists only some of a lakehouse's tables, although every Delta table is already in OneLake. Seen twice: nine of eleven tables after a three-day pause, and eight of eleven after a 20-second pause, which was complete about nine seconds later | `Test` already waits for it: it lists the tables again every five seconds for up to three minutes, so a short delay is normal. If it still fails, look in the lakehouse's `Tables` folder: if a table folder is really absent, re-run `-Action Deploy`. `--table-wait <seconds>` changes the wait, and `0` lists once |
| `FABRIC-*` fails with an empty response or a JSON parse error | The ontology endpoint can answer an empty `200 OK` when a question takes about a minute or longer | Re-run `-Action Test`. The test already retries each question and allows 120 seconds |
| `FABRIC-2` fails and the detail lists the numbers that are missing | The agent answered with the quantity on hand instead of the available quantity, or the retail data changed upstream | Compare with the table in [13](./13-live-deployment.md#what-the-live-data-returns). The data is downloaded from a repository's `main` branch, so update `expectations.json` and the click-through together if it changed |
| The Work IQ lane returns nothing | Not part of the script. It needs a Microsoft 365 Copilot licence, tenant enablement and the seeded emails | [Work IQ returns nothing](#work-iq-returns-nothing) and [13](./13-live-deployment.md#seed-the-work-iq-mailbox) |
| `Teardown` cannot delete the resource group | Resources are still being created, or a policy blocks deletion | Wait and retry; check the resource group in the portal |

> [!TIP]
> Re-running `-Action Deploy` is the normal fix for a transient failure. It re-checks everything, skips what exists and continues. Logs are not stored: pipe the output to a file with `Tee-Object` if you want a record.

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

*Last updated: 2026-12-21*
