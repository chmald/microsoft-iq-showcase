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

This page helps you work out why an IQ returned nothing, returned too little, or returned the wrong thing, why a lane of the live app is silent, and why the click-through page might not load. It leads with a triage table, then one section per IQ with the order in which to check. Most "silent" results are permission trimming, missing billing, or the wrong access path, not a broken product.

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
| A live app lane says **Not set up**, **Sign in needed**, **Blocked** or **Error**, or the app will not start | <img src="./assets/icons/dev-console.svg" width="24" alt="Live app"/> | A setup step is still open (the Work IQ app, billing or sign-in, the Web IQ key, a paused capacity), or the port is taken | [The live app](#the-live-app) |
| Work IQ answers `AADSTS65002` | <img src="./assets/icons/m365-people.svg" width="24" alt="Work IQ"/> | The call used the azd or Azure CLI sign-in, which Microsoft has not authorized for Work IQ | [Work IQ returns nothing](#work-iq-returns-nothing), second row |
| Work IQ says its AI credit quota is used up (`QuotaExhausted`) | <img src="./assets/icons/m365-people.svg" width="24" alt="Work IQ"/> | The credits, a spending limit or the prepaid balance behind Work IQ ran out. Retrying does not help | [13 - Work IQ credits](./13-live-deployment.md#work-iq-credits) |

## Troubleshooting decision tree

[![Troubleshooting decision tree](./assets/troubleshooting-decision-tree.png)](./assets/troubleshooting-decision-tree.png)

<sub>Editable source: [`assets/troubleshooting-decision-tree.drawio`](./assets/troubleshooting-decision-tree.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

## Work IQ returns nothing

Check in this order. Each step removes one whole class of cause.

| Check | Why it matters | Fix |
|---|---|---|
| Is the caller a signed-in user (delegated)? | Application-only authentication is not supported; on-behalf-of is | Use a delegated user token |
| Does the token come from the Work IQ app you created, not from azd or the Azure CLI? | Microsoft Entra answers `AADSTS65002` when the Azure CLI client asks for the `WorkIQAgent.Ask` scope: Microsoft has not pre-authorized that client for Work IQ. The azd identity works for the Azure, Search and Fabric lanes and never for Work IQ | Create the app with `-Action WorkIqSetup`, then sign in as yourself with `-Action SignIn` ([13](./13-live-deployment.md#set-up-work-iq)) |
| Has an admin enabled and consented? | Enablement and consent are required. `AADSTS65001` means consent for the app is missing | Ask a tenant admin; run `-Action WorkIqSetup` as a Global Administrator, which grants tenant-wide consent; see the [permissions page](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/permissions) |
| Do billing and a spending policy cover the caller? | `retrieve` needs usage-based billing for Copilot Credits and a spending policy | Set both up in the Microsoft 365 admin center |
| Are the caller's credits used up? | Work IQ can fail with `QuotaExhausted` and "No AI credits are currently available for this user", even when the tenant has prepaid credits ([Cost considerations](https://learn.microsoft.com/en-us/plugins/cost-considerations)). Retrying does not help | A billing administrator raises the limit, adds prepaid capacity or enables pay-as-you-go billing ([13](./13-live-deployment.md#work-iq-credits)) |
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
| `-Action WebIqKey` says the key was not saved, or the lane says **Blocked** with `AuthInvalidApiKey` (HTTP 401) | The key was mistyped, revoked, or created for another profile. Web IQ checks the key before the action saves it | In the Web IQ Developer Portal open Profile Management, then Authentication, and create a new key. Run `-Action WebIqKey` again and paste it |
| `-Action WebIqSetup` stops with "Web IQ is not enabled for this subscription" | Web IQ has to be enabled for a subscription before an account can be created, and it needs a paid subscription | Ask your Microsoft account representative to enable it, then run the action again. No resource was created |
| The account exists but the lane says **Not set up** | The account is only the Azure side. The key comes from the portal, which has no API | Connect the account by its resource ID at `https://webiq.microsoft.ai/`, create the key, then `-Action WebIqKey` ([13](./13-live-deployment.md#set-up-web-iq)) |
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
| `Test` skips `WORK-1` and `WORK-2`, or `WEB-1` and `WEB-2` | A prerequisite is missing, and the row says which: the Work IQ app was never created, nobody has signed in, or there is no Web IQ key | Run the action the row names: `-Action WorkIqSetup`, `-Action SignIn`, or `-Action WebIqSetup` then `-Action WebIqKey` ([13](./13-live-deployment.md#set-up-work-iq)). Add `-RequireWorkIQ` or `-RequireWebIQ` when a skip should count as a failure |
| `Test -RequireWorkIQ` or `-RequireWebIQ` fails with "required (--require-work-iq) but not verified" | The check could not run, or the service refused it. The rest of the row says why | Fix the cause the row names, then run `-Action Test -Only work` (or `-Only web`) again |
| `WORK-2` warns "Work IQ answered, but the three seed emails are not in the signed-in user's Inbox yet" | Work IQ is reachable, but the answer did not mention the hammer emails: they are not in the signed-in user's mailbox, or Microsoft 365 has not indexed them yet | Send the three emails ([13](./13-live-deployment.md#seed-the-work-iq-mailbox)), wait a few minutes and run `-Action Test -Only work` again |
| `WORK-2` fails with "Work IQ says your AI credit quota is used up" | Work IQ answered with its credit-quota error: the credits, a spending limit or the prepaid balance are used up. `WORK-1` still passes | A billing administrator restores them ([13](./13-live-deployment.md#work-iq-credits)), then run `-Action Test -Only work` |
| The Work IQ lane returns nothing | The usual causes are billing, consent and the user's own access | [Work IQ returns nothing](#work-iq-returns-nothing) and [13](./13-live-deployment.md#set-up-work-iq) |
| `Teardown` cannot delete the resource group | Resources are still being created, or a policy blocks deletion | Wait and retry; check the resource group in the portal |

> [!TIP]
> Re-running `-Action Deploy` is the normal fix for a transient failure. It re-checks everything, skips what exists and continues. Logs are not stored: pipe the output to a file with `Tee-Object` if you want a record.

## The live app

Problems with `-Action App` and the page it serves ([14](./14-live-app.md)). A lane never shows a stack trace: it says **Not set up**, **Sign in needed**, **Blocked** or **Error**, and the message names the next step. Find the symptom below.

| Symptom | Likely cause | Fix |
|---|---|---|
| The app stops with "Cannot listen on port 8787" (Windows error 10048) | Another copy of the app, or another program, already holds the port. The app takes the port exclusively on Windows, so a second copy cannot quietly share it and answer the first one's requests | Close the other copy (Ctrl+C in its window), or start this one on a free port: `-Action App -Port 8788` |
| The page behaves like an older version, or a lane never answers after you changed something | An older copy of the server is still running and still owns the port | Stop it, then start the app again. Check for a leftover `python` process that was started from the sample's `.venv` |
| The page or the browser says "This server answers only on its own local address" or "Requests must come from the app's own page" (HTTP 403) | The page was opened through another host name, from another site, or a script called the server without the app's header. The server answers only its own page | Open `http://localhost:8787/` (or `127.0.0.1`) directly in the browser |
| The Work IQ chip says **Not set up** | The Work IQ Microsoft Entra app has not been created | `-Action WorkIqSetup` as a Global Administrator or Cloud Application Administrator |
| The Work IQ chip says **Sign in needed**, or it did yesterday and does not today | Nobody has signed in, or the saved sign-in expired or was removed (a password change, a Conditional Access policy or a cleared token cache) | Choose the chip, or run `-Action SignIn`. On a machine without a browser add `-DeviceCode` |
| The sign-in window never finishes | The browser did not open, opened on another desktop, or the pop-up was blocked | Run `-Action SignIn -DeviceCode`, open the address it prints on any device and enter the code |
| The sign-in says `AADSTS65001` (consent required) | Tenant-wide consent for the Work IQ app is missing | Run `-Action WorkIqSetup` again as a Global Administrator |
| The Work IQ lane says **Blocked** (HTTP 403) | Work IQ is billed per use. The Work IQ API is not enabled for the tenant, the user is not covered by a Copilot credits spending policy, or there is no Microsoft 365 Copilot licence | Set up billing in the Microsoft 365 admin center ([13](./13-live-deployment.md#set-up-work-iq)), then ask again. If you rely on a licence instead, the IQ Deep Dive admin guide says it can take 15 to 30 minutes to propagate |
| The Work IQ lane says **Blocked**: "Work IQ says your AI credit quota is used up" | The credits, a spending limit or the prepaid balance behind Work IQ ran out. The other lanes still answer, and the written answer lists Work IQ under what it could not tell | A billing administrator restores them; asking again does not help ([13](./13-live-deployment.md#work-iq-credits)). Untick the Work IQ lane to carry on without it |
| The Work IQ lane answers but says it found nothing about the hammer | The three seed emails are not in your mailbox, or Microsoft 365 has not indexed them | [13](./13-live-deployment.md#seed-the-work-iq-mailbox). Wait a few minutes after sending |
| The Web IQ chip says **Not set up** | There is no key in the sample's `.env` | `-Action WebIqSetup`, the two portal steps, then `-Action WebIqKey` ([13](./13-live-deployment.md#set-up-web-iq)) |
| The Web IQ lane says **Blocked** | Web IQ rejected the key (HTTP 401 `AuthInvalidApiKey`, or 403) | Create a new key in the Web IQ Developer Portal and run `-Action WebIqKey`; it checks the key before it saves it |
| The Fabric IQ lane says **Blocked**: "The Fabric capacity is not running" | The capacity is paused | `-Action Resume`, then ask again |
| The Fabric IQ lane takes a minute, or says **Error** with an empty answer | The ontology endpoint needs about 30 seconds for a question and can take longer. The lane retries up to three times | Run **this IQ** again. If it keeps failing, run `-Action Test -Only fabric` and read the failing row |
| The Fabric IQ lane says the data agent's ontology source is unavailable | A known gap in the pinned sample: the data agent's ontology source does not work in the tested tenant, although the ontology answers on its own endpoint | Leave the lane on its default, the ontology |
| The Foundry IQ lane says **Error** with "returned no passages" | The knowledge base has no document that matches the question, or the sign-in's role assignments have not propagated yet | Ask a question the HR or health documents can answer, or wait a few minutes after a deployment |
| The answer step fails, or the model plan is ignored | The chat deployment is missing from the sample's `.env`, or your role on the Foundry resource has not propagated (the model answered HTTP 401 or 403) | Run `-Action Check` and `-Action Deploy`, then try again. Planning is optional: if it fails, every IQ gets the question as typed |
| The answer cites fewer sources than the lanes returned | The model cited only the evidence it used, and the server drops any citation that is not in the evidence | Open the evidence cards. Nothing is hidden: a card the answer does not cite is simply unused |
| Verify shows `SKIP` for Work IQ or Web IQ | A prerequisite is missing, and the row says which | The same actions as above. A skip is honest, not a failure |

> [!TIP]
> The header chips are built from your settings only, so they cost nothing and tell you the state before you ask anything. A chip that says **ready** only means the settings are present; the lane itself reports whether the service answered.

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

*Last updated: 2026-12-22*
