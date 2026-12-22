# Changelog

All notable changes to this pattern are recorded here. The pattern uses semantic versioning, and dates use the ISO 8601 format.

## [Unreleased]

### Added

- **A way to learn whether Fabric will create the IQ items, before you wait 30 minutes to find out.** `-Action Check -ProbeFabricIQ` creates a throwaway ontology and a throwaway data agent in the Fabric workspace, deletes them, and reports whether Fabric created them or refused (`403 FeatureNotAvailable`, with the tenant setting to change). `Deploy` runs the same probe right after the workspace exists, before the long provisioning step. Microsoft documents no read-only way to ask whether a tenant setting is on (the admin API needs `Tenant.Read.All`, which the Azure Developer CLI's token lacks: `403 InsufficientScopes`), so the probe creates and deletes something. Probe names use letters and digits only, because the ontology rejects a hyphen with `400 InvalidInput`; the first live run of the probe found that.
- **`-RequireFabricIQ`.** `Deploy` stops before provisioning when Fabric refuses to create an ontology or a data agent, and `Test` (`--require-fabric-iq` in the smoke test) fails, instead of skipping, every Fabric IQ check that could not run. It cannot be combined with `-SkipFabric`, a `fabric` option of `none` or `-Only foundry`.
- **Data agent checks in the smoke test.** `FABRIC-AGENT-1` to `FABRIC-AGENT-3` ask the published data agent through its MCP endpoint (`FABRIC_DATA_AGENT_MCP_URL`), one question for each of its three sources: the web analytics semantic model, the review graph and the ontology. An optional `knownGap` note on an agent check turns a wrong answer into a warning that carries the note; a right answer still passes, so a gap that closes needs no edit.
- **Tests** for the probe (five different Fabric answers), the strict gate, the stale-identifier cleanup, the data agent checks, the known-gap rule and the toolbox policy. They run the real wrapper functions and the real smoke test with the Fabric calls stubbed, and each behavior was mutated once to prove a test fails without it.
- **A live app that asks all four IQs one question.** `./scripts/live/live-demo.ps1 -Action App` starts `samples/live-app/`, a small local server and page. It sends one business question to Work IQ, Fabric IQ, Foundry IQ and Web IQ in parallel, shows what each returned with its sources, and has the chat model in your Foundry project write one answer whose citations the server checks against the evidence. A Verify view runs the smoke test from the page. The story, the prompt library and every default come from `scenario.json`, so another domain needs no code change. The server listens on this machine only, checks the Host of every request and that every POST comes from its own page, never sends a key or a token to the browser and sets a strict Content Security Policy. On Windows it binds its port exclusively: the first live run found that the standard library's address reuse let a second copy bind the same port and silently take over the first one's requests.
- **Live Work IQ and Web IQ checks in the smoke test.** `WORK-1` and `WORK-2` call the Work IQ gateway as the signed-in user (the tools list, then a question about the seed emails). `WEB-1` and `WEB-2` call the Web IQ web and news search and require a URL on every result, so an answer can cite it. `-Only work`, `-Only web`, `-RequireWorkIQ` and `-RequireWebIQ` (`--require-work-iq`, `--require-web-iq` in the smoke test) join the existing options. Without a sign-in or a key a check is skipped with the step it needs, and a call that was set up and refused fails with the fix. `WORK-2` is a warning, not a failure, when Work IQ answers but the seed emails are not in the mailbox. All four checks passed against the demo tenant on 2026-12-22.
- **A used-up Work IQ credit quota is a refusal an administrator can fix, not a generic error.** The Work IQ gateway reports it as an ordinary HTTP 200 reply that carries an error ("The caller has exhausted the AI credit quota for WorkIQ. An AI credit request has been submitted, please contact your admin to resolve."), and Microsoft documents the same condition as `QuotaExhausted` ("No AI credits are currently available for this user. Please request more credits from your admin."). The lane and `WORK-2` now recognise both wordings, show **Blocked** and say what a billing administrator has to restore: the policy's limits, the prepaid capacity or the Azure billing method behind it. Retrying does not help. A new section, [Work IQ credits](docs/13-live-deployment.md#work-iq-credits), lists the causes and the four fixes Microsoft documents, and says how to rehearse without spending credits.
- **Five wrapper actions.** `WorkIqSetup` runs the sample's own `infra/create-workiq-entra.py` and so creates the Microsoft Entra app with tenant-wide consent. `SignIn` signs you in to Work IQ through that app, in a browser or with `-DeviceCode`. `WebIqSetup` registers `Microsoft.WebIQ` and creates the account the way Microsoft Learn documents it, and explains a subscription that Web IQ is not enabled for. `WebIqKey` checks a key with one search and saves it only when Web IQ accepts it. `App` starts the live app. `Check` reports the readiness of each, and `Teardown` also deletes the Entra app that `WorkIqSetup` created, found by its generated name, and removes the saved sign-in.
- **Why Work IQ needs its own app.** Microsoft Entra answers the Azure CLI client that azd uses with `AADSTS65002` for the Work IQ scope, because Microsoft has not pre-authorized it, so no azd identity can call Work IQ. The sign-in goes through the customer-owned app that the sample already defines. azure-identity keeps the refresh token in the operating system's encrypted cache, and the account record in the git-ignored `work-iq-signin.local.json` holds only the authority, client and tenant identifiers, the account identifier and the user name.
- **Documentation.** A new page, [14 - The live app](docs/14-live-app.md), with a new architecture diagram and two screenshots of the live run, and a full runbook from the first check to the clean-up with a gate for each step, including the ones only a person can do; "Set up Work IQ", "Work IQ credits" and "Set up Web IQ" in page 13; step 9 in the manual path (13b); "The live app" in the troubleshooting page (05); and the live-app options in the configuration reference (12).
- **Tests.** 69 tests are new (159 in all, up from 90): the four lane clients, the Work IQ sign-in, the answer and its citations, the server and its protections, the new smoke test checks, and the new wrapper actions. Eight behaviors were each broken once to prove a test fails without them: the Work IQ `403` mapping, the citation filter, the Host check, the exclusive port, the rule that a Web IQ result needs a URL, the rule that a refused call fails and is not skipped, the rule that a rejected Web IQ key is not saved, and the rule that no token is issued without a saved sign-in. The credit-quota mapping and the refused-request body check were each broken once as well.

### Changed

- **A toolbox 404 now earns one more provisioning pass instead of being final.** Foundry answers the sample's toolbox step with 404 for about half an hour after a project is created: `Project not found` on the first pass and `Subdomain does not map to a resource` on the second in the 2026-12-21 redeploy. The third pass cleared it and the run ended with exit code 0. The earlier rule (report it, never retry it) would have ended that run with exit code 2. A toolbox that still fails is reported once, as before, and it cannot stop an ontology tenant-setting failure from being final.
- **Documentation.** The live results, the new options, the data agent finding and the timings are in the README and pages 02, 03, 04, 05, 06, 07, 09, 10, 11, 12, 13 and 13b. The evidence image is rendered again from the 2026-12-22 report, and the testing matrix and data map diagrams now show all four IQs as live-tested.
- **The smoke test and the app share one set of IQ clients.** The calls, retries and judging moved into `scripts/live/iq_common.py` and `iq_lanes.py`, so the page and `-Action Test` cannot disagree about what an IQ returned.
- **Badges.** `live-tested-iqs.svg` now says "all four IQs", the unused "not live-tested" badge is removed, and the pages for Work IQ, Web IQ and the four IQs together say "Partly live-tested" instead of "Static only": their explainer text comes from Microsoft's documentation, and their live segments were run.
- **The answer prompt.** The first live run of the app showed two slips in the written answer: a summary called 30 *available* units "on hand" (the sample has 41 on hand and 30 available, which is the distinction the story turns on), and a gap read "signInRequired". The prompt now tells the model to keep each figure under the exact label the evidence gives it and describes an IQ that returned nothing in words ("sign-in needed", "not set up"). The next live run wrote "30 available units". The label rule is an instruction, not a check, and the docs say so.
- **Work IQ's prerequisites are described as Microsoft documents them.** The pages said a Microsoft 365 Copilot licence was needed. Microsoft Learn documents usage-based billing for a tenant without a licence (a spending policy in the Microsoft 365 admin center, backed by an Azure subscription), and the sample's own admin guide documents the licence route. The sources do not agree on whether a licence alone is enough, so the docs name the billing route and say that the first call decides: a `403` means the entitlement is missing.

### Fixed

- **A redeploy no longer trusts identifiers from a deleted workspace.** The sample records what it creates in its `.env` and trusts it. After a teardown, the identifiers of items in the deleted workspace stayed there and could satisfy the completeness check. `Deploy` now removes the Fabric item identifiers that belong to another workspace before it provisions, and `Teardown` removes them after it deletes the workspace.
- **The lakehouse table check no longer fails right after a Fabric capacity resumes.** For a while after `-Action Resume`, Fabric lists only some of a lakehouse's tables although OneLake holds every Delta table, so `FABRIC-LH-1` reported `missing: stores` on a healthy deployment (nine of eleven tables listed after a three-day pause, eight of eleven after a 20-second pause). The smoke test now lists the tables again every five seconds, for up to three minutes, and still fails if an expected table is missing after that. `--table-wait` changes the wait, and `0` lists once, as before. Checked live on 2026-12-21: after a pause and a resume the first listing was incomplete, and the check passed once it had waited seven seconds.
- **A paused Fabric capacity is skipped, not failed.** With the capacity paused, `-Action Test` reported three lakehouse failures (`could not list lakehouses`, 404), although the script and the troubleshooting page said the Fabric checks would be skipped. Fabric answers a paused capacity with the error code `CapacityNotActive`, so the lakehouse checks, and the ontology checks when an ontology exists, are now skipped with "the Fabric capacity is not running". Any other error still fails.
- **The lakehouse table check matches table names exactly.** It compared substrings, so `suppliers` counted as found when only `product_suppliers` was listed, and the wait for a complete listing could end early. Each expected table must now be listed under exactly that name, ignoring case.
- **The live app no longer answers a refused request before it has read the request.** Replying 403 to a POST and closing the connection with the body still unread can reset the connection on Windows. Eight of 600 refused POSTs (about one in seventy-five) reached the caller as a connection reset instead of the 403, and the full test suite failed once because of it. The refusal itself always held: no refused request ran anything. The server now reads and drops the body before it answers, and all 1,800 refused requests sent afterwards got the 403. A test checks that the answer waits for the body.

### Live validation (2026-12-21)

The deployment ran in a demo tenant: `swedencentral`, Azure AI Search Basic, an existing Fabric F4 capacity, both repositories at the pinned commits, after the resource group and the Fabric workspace had been deleted, with the ontology tenant setting on. `-Action Deploy` needed three provisioning passes (the pinned Fabric SDK's `KeyError` on the first, the toolbox 404 on the second) and ended with exit code `0` after 49 minutes, with no warnings. `-Action Deploy -RequireFabricIQ` then re-ran on the existing deployment: it probed first, took 15 minutes and also ended with exit code `0`. `-Action Test -RequireFabricIQ` took 3 minutes, ran 16 rows and ended with exit code `0`.

| IQ | Result |
|---|---|
| Foundry IQ | Passed 3 of 3 |
| Fabric IQ, lakehouse data | Passed 3 of 3 |
| Fabric IQ, ontology | Passed 5 of 5: the endpoint lists `ask_ontology`, `list_ontology_entities` and `list_ontology_rules`; the entity types Store, Inventory, Product, Supplier and Category exist; the hammer stock (Seattle 30, Tacoma 106), the missing Bellevue row and the supplier lead times (12 and 3 days) come back in natural language |
| Fabric IQ, data agent | Passed 2 of 3: revenue 126,956.69 with conversion rate 12.25% from its semantic model, and Battery life, Durability and Ease of use with 16 mentions each from its review graph. The ontology question is a known gap (a warning) |
| Work IQ, Web IQ | Not run on this date; see 2026-12-22 |

### Live validation (2026-12-22)

The smoke test was re-run on the same deployment after the Work IQ and Web IQ checks were added and the shared test code was moved. The setup actions then ran against the demo tenant, and each real endpoint was called once with a deliberately invalid credential. Then the tenant's user signed in to Work IQ, sent the three seed emails to themselves and made a Web IQ key, and the full test and the live app ran with every IQ set up.

| What | Result |
|---|---|
| `-Action Test`, before the Work IQ and Web IQ steps | 13 passed, 0 failed, 1 known gap (the data agent's ontology source, a warning), 4 skipped: `WORK-1`, `WORK-2`, `WEB-1` and `WEB-2`, each with the step it needs |
| `-Action WorkIqSetup` | Created the single-tenant Microsoft Entra app and granted tenant-wide consent for `WorkIQAgent.Ask` |
| `-Action WebIqSetup` | Registered `Microsoft.WebIQ` and created the account (kind `WebIQ.Grounding`, SKU `G3`, location `global`); it reached `Succeeded`, so Web IQ is enabled for the subscription |
| The Work IQ gateway, invalid token | `401 InvalidAuthenticationToken`, shown by the lane as "Sign in needed" |
| A Web IQ search, invalid key | `401 AuthInvalidApiKey`, shown by the lane as "Blocked" with Web IQ's own message |
| `-Action Test -RequireWorkIQ -RequireWebIQ` | 17 passed, 0 failed, 0 skipped, 1 known gap (the data agent's ontology source, a warning), exit code `0`. `WORK-1`: the gateway listed its tools, including `ask`. `WORK-2`: Work IQ answered the question about the seed emails, in about 33 seconds. `WEB-1` and `WEB-2`: three results each, and every result carried a URL |
| Work IQ's credits, later the same day | Work IQ answered with its credit-quota error, as an ordinary HTTP 200 reply. `WORK-1` kept passing and `WORK-2` failed within a few seconds with the fix. The cause was not checked in the tenant's administrator settings |
| The live app's story | Fabric IQ (28.3 s), Foundry IQ (10.3 s) and Web IQ (0.8 s) answered in parallel, the Work IQ lane said **Blocked** with the fix, and the model then wrote one cited answer in 9.3 s that named the gap: about 38 seconds in all |
| The live app's Verify view | All four areas run from the page in 162 seconds, with the same rows as `-Action Test`: 16 passed, 1 known gap and 1 failure (`WORK-2`, the credit quota) |
| Sign-in plumbing | The persistent token cache and the sign-in record round-trip were exercised offline on this Windows on ARM machine, and the tenant's user then completed the interactive sign-in |

### Known gaps

- **Work IQ's credits ran out during testing, so no screenshot shows Work IQ answering inside the live app.** The full run passed both Work IQ checks, and later that day Work IQ answered with its credit-quota error. Which limit was reached (the policy, the user, the prepaid balance or the billing method) was not checked. The lane and the smoke test report it as **Blocked** with the fix. When a billing administrator has restored the credits, the story can be run again and the two live-app screenshots refreshed.
- **The sample's data agent cannot use its ontology source.** It answers from its graph and semantic model but says its ontology source is "currently unavailable", while the ontology answers the same questions on its own endpoint. Tried without effect: waiting more than an hour (Microsoft Learn says the ontology context refreshes about every 10 minutes), publishing the agent again, switching it to the preview runtime, which Microsoft lists as adding "Ontology as context" (the message changed to "unreachable", the answer did not), and refreshing the lakehouse's SQL analytics endpoint metadata (all eleven tables were already synced). The agent was then put back on the standard runtime with its original description. The likely cause is that the sample attaches the ontology through the agent's item definition, a source type that Microsoft's published definition schema does not list, and whose own schema URL returns 404. That is a conclusion from the evidence, not a confirmed cause.

### Verification

Claims added in this round were checked on 2026-12-21 against Microsoft Learn and the public definition schemas.

- **Tenant settings.** The ontology needs **Users can create Fabric items** and **Users can create ontology (preview) items**; the data agent needs **Users can use Copilot and other features powered by Azure OpenAI**. A change can take up to 15 minutes in general and up to an hour according to the data agent guide. A read-only availability check and the meaning of `FeatureNotAvailable` on creation are not documented, so the docs call that reading the likely one.
- **Data agent definition.** The public `dataSource` schema lists `lakehouse_tables`, `lakehouse`, `data_warehouse`, `kusto`, `semantic_model`, `graph`, `mirrored_database` and `mirrored_azure_databricks`, and no ontology. The runtime is `experimental.enableExperimentalFeatures` in the staging settings, changed through `PATCH .../dataAgents/{id}/staging/settings` and applied by `POST .../staging/publish`; a published agent keeps the runtime it was published with.
- **Data agent runtime.** The standard runtime is the default for new agents. The preview runtime lists "Ontology as context" among its additions.

Claims added with the live app were checked on 2026-12-22 against Microsoft Learn and the pinned sample's code.

- **Work IQ.** The gateway, the `ask` tool and the `WorkIQAgent.Ask` scope come from the sample's `notebooks/_shared.py` and `infra/create-workiq-entra.py`. For billing, Microsoft Learn documents usage-based billing for a tenant without a licence (a Global or Billing Administrator selects an Azure subscription and a spending policy in the Microsoft 365 admin center), and the sample's admin guide describes the licence route. The two do not say whether a licence alone is enough, so the docs say the first call decides. The charge comes from Microsoft's licensing page for Work IQ general availability: a variable charge for the Chat and Context APIs and 0.1 Copilot Credits per Tool API call. An earlier draft cited a short link for this that could not be traced to a page; it was replaced with that page, and the docs tell you to confirm the cost in your own usage reports.
- **Web IQ.** The endpoint, the `x-apikey` header and the request fields come from the Web IQ quickstart. The account's resource type, kind, SKU and API version come from "Deploy with the Azure CLI". Web search is listed at $7 per 1,000 calls, with 15 queries per second by default. A key can be created only in the Web IQ Developer Portal, and Learn says never to put it in client-side code, so the app keeps it on its server. Creating the account fails until Web IQ is enabled for the subscription, and Azure credits cannot pay for it.

Claims added with the Work IQ credit-quota handling were checked on 2026-12-22 against Microsoft Learn.

- **The error and its causes.** The cost considerations page documents that a Work IQ request "can fail with QuotaExhausted" and the message "No AI credits are currently available for this user. Please request more credits from your admin.", that this can happen even when the tenant has prepaid credits, that a spending policy "defines limits, not a reserved credit allocation", and that a Microsoft 365 Copilot licence does not replenish the Work IQ API credit balance. It names what a billing administrator checks (the available prepaid capacity, and the policy's service selection, policy limit, per-user limit and billing method) and three fixes: release unused environment allocations, add prepaid capacity and enable pay-as-you-go billing through an Azure subscription as the billing method.
- **Raising a limit.** The usage-based billing page documents editing a policy: Copilot, then Cost Management, the Configuration tab, select the policy, change the spending limits in the details fly-out and save. It calls the per-user limit optional, says a user who reaches a limit "can request more credits" and stays on the assigned policy, and says moving a user between policies "doesn't reset the user's consumption". It does not say where an administrator approves the request the gateway submits, so the docs do not claim a place.
- **What stays open.** Which of those limits the tested tenant reached was not checked, and the gateway's own wording ("The caller has exhausted the AI credit quota for WorkIQ.") differs from the wording on the Microsoft page, so the lane matches both.

## [1.1.0] - 2026-12-18

The story now runs on Microsoft's public sample data, and one script deploys that data into your own tenant. The deployment was run for real and tested; the results are below.

### Added

| Area | What shipped |
|---|---|
| One-command deployment | `scripts/live/live-demo.ps1` with `Plan`, `Check`, `Deploy`, `Test`, `Pause`, `Resume` and `Teardown`. It runs Microsoft's `microsoft/iqdeepdive` and `microsoft/iq-series` repositories at pinned commits in one environment, refuses to start unless the Azure Developer CLI is signed in to the tenant you named, and ships no infrastructure of its own |
| Smoke test | `scripts/live/smoke_test.py` and `expectations.json` judge the live knowledge bases, the lakehouse data and, when it exists, the ontology against the facts the story uses |
| Pins | `scripts/live/upstream.lock.json` pins both repositories, and the dataset commit, to full SHAs |
| Manual path | [13b - Manual deployment](./docs/13b-manual-deployment.md): the same environment with plain commands and the portal |
| Live evidence | A Live validation section in [04 - Testing](./docs/04-testing.md#live-validation) with a rendered result image, and a timing table in [13](./docs/13-live-deployment.md#how-long-it-takes) |
| Regions | Region tiers, a component availability matrix, model retirement dates and read-only verification commands in [02 - Prerequisites](./docs/02-prerequisites.md#regions-clouds-and-availability) |
| Diagrams | `live-deployment-flow`, and updated `testing-matrix`, `run-the-demo-flow`, `configuration-flow` and `live-demo-data-map` |
| Tests | `tests/test_live_scripts.py` (pins, wrapper behaviour that needs no network, the smoke test's judging logic) and `tests/test_public_safety.py` (no identifiers or machine paths in committed files); new guards in `tests/test_configuration.py` |
| Badges | Microsoft sample data, one command, manual path, live-tested, partly live-tested and not live-tested |

### Changed

- **The story.** The click-through, its three screenshots and the story diagrams now use Microsoft's sample data for a fictional home-improvement retailer: store inventory, suppliers and the HR role library. The numbers in the story (for example Seattle 30 available and Tacoma 106) are the numbers the live lakehouse returns.
- **Docs 03, 04, 05, 07, 10, 11 and 12** describe three ways to run the demo, the live results, live-deployment troubleshooting and every new setting.
- **`docs/13-live-demo-data.md` is replaced** by [13 - Live deployment](./docs/13-live-deployment.md). The old page described the sample repositories; the new one deploys them.
- **The README** gained an Azure quick start with copy-paste commands and a Live validation section.
- **Validation badges** are now per page: pages with live evidence say so, and pages that rely on documentation alone keep "Static only".

### Live validation

The deployment ran on 2026-12-18 in a demo tenant: `swedencentral`, Azure AI Search Basic, an existing Fabric F2 capacity in another region, both repositories at the pinned commits. `-Action Test` then ran against it. After the wrapper was fixed, the whole sequence ran again from nothing: `-Action Teardown`, a deleted checkout cache, a fresh identifiers file copied from the template, `-Action Plan`, `-Action Check`, `-Action Deploy` and `-Action Test`. The results below are from that clean run, and the first run gave the same ones.

| IQ | Result |
|---|---|
| Foundry IQ | Passed 3 of 3: the knowledge base exposes `knowledge_base_retrieve`, a role question returns the Chief Operating Officer from the role library, and the NASA knowledge base returns cited sources |
| Fabric IQ, lakehouse data | Passed 3 of 3: eleven Delta tables; the hammer is at 30 available in Seattle and 106 in Tacoma, with no row for three stores; supplier lead times of 12 and 3 days |
| Fabric IQ, ontology | Blocked. Fabric answered `403 FeatureNotAvailable` because the tenant setting "Users can create ontology (preview) items" was off. The graph, semantic model and report were created |
| Work IQ | Not run: needs a Microsoft 365 Copilot licence, tenant consent and seeded mail |
| Web IQ | Not run: needs a preview key |

Timings, measured from nothing: local setup about 1.5 minutes, Azure resources about 14 (Azure AI Search alone 9), Fabric items 7 to 11, the IQ Series seed 12 seconds, the smoke test about 35 seconds. A first deployment took 30 minutes end to end, including one automatic retry of the Fabric steps. `-Action Teardown` took 6.5 minutes and was checked afterwards: the resource group was gone, no soft-deleted Foundry account was left, the Fabric workspace was deleted and the shared capacity was untouched.

### Defects found by deploying, and fixed

| Finding | Effect | Fix in the wrapper |
|---|---|---|
| Microsoft's post-provision hook carries on after a failed step | `azd provision` exited 0 with Fabric items missing, or with the toolbox not finished | Reads the failed scripts from the hook's output, checks that every Fabric identifier exists, and retries up to four passes while a step can still make progress |
| Foundry rejected the toolbox's default-version update with 404 "Project not found" for about half an hour after a redeploy | The toolbox's default version was not set, and retrying inside the run only cost another Fabric pass | Reports the step, exits 2 and does not retry it. A re-run about 35 minutes after the project was created succeeded (the toolbox was also deleted once while diagnosing, so time and the deletion are both candidates). The first deployment did not hit it, the cause was not found, and only hosted agents use the toolbox |
| The pinned Fabric SDK raises `KeyError: 'status'` on a synchronous lakehouse create | The item is created, then the step crashes | The next pass takes the "already exists" path and continues |
| Microsoft's Bicep outputs overwrite the capacity settings with empty values | An existing capacity was not used | Creates or reuses the workspace itself and merges the settings back |
| The package index on the machine differs from the sample's lock file | `uv sync --locked` failed | Re-locks against your index with identical versions, then verifies |
| No native wheel for a dependency on Windows on Arm | The Python environment could not be built | Picks an x64 interpreter automatically |
| A tenant setting was off | The ontology could not be created, and retries only wasted time | Stops retrying the ontology, finishes the rest, exits 2 and names the setting |
| A failed step was reported as success | The wrapper printed "Deployed" | Checks the outcome of each step and prints what is missing |
| `-Action Plan` listed the Fabric capacity step after the azd step | The printed plan did not match what `Deploy` does | The plan lists the steps in the order `Deploy` runs them |

### Verification

Claims were checked on 2026-12-18 against Microsoft Learn and, where the service can answer, against the subscription's management APIs.

- **Models.** The management API lists `gpt-5.4` (`2026-03-05`) and `text-embedding-3-large` (`1`) with a Global Standard SKU in 21 of the 22 regions checked, and schedules their retirement for 2027-09-02 and 2028-02-09.
- **Azure AI Search.** Free and Basic tiers both support agentic retrieval. Microsoft Learn marks `eastus2` and `germanywestcentral` as in high demand for new services, and the offerings API lists no Free or Basic tier there. `norwayeast` and `southindia` have no agentic retrieval.
- **Fabric billing.** Pausing a capacity stops compute billing only. OneLake storage keeps billing, and overage that has already accumulated is charged.
- **Pricing links.** The pricing pages for Azure AI Search, Microsoft Fabric, Azure OpenAI and Microsoft Foundry were checked and corrected.
- **Search API version.** The pinned sample calls the knowledge base endpoint with `2026-05-01-preview`. Microsoft Learn now names newer versions, so the smoke test takes `--kb-api-version`.
- **Naming.** Microsoft Learn and the pricing page now title the service *Foundry IQ (Azure AI Search)*, while the Azure resource type and Microsoft's samples still say Azure AI Search. This pattern uses Azure AI Search for the resource and Foundry IQ for the capability, and says so on the pages where it matters. Revisit when the resource type and samples follow.

### Known gaps

- **Work IQ and Web IQ were not exercised live.** Their rows in the smoke test are readiness information only.
- **The ontology and data agent were not created.** The ontology checks (`FABRIC-1` to `FABRIC-4`) have never run against a live endpoint, and the ontology tool names and response handling come from Microsoft's sample notebooks. After an administrator enables the tenant setting, re-run `-Action Deploy` and `-Action Test`.
- **The manual path was not run end to end.** Its Azure CLI commands, and the `az provider show` example in the prerequisites, were not executed. The deployment script and the REST calls in the region snippet were.
- **Timings come from one run.** A busy region can be slower.
- **The script targets the Azure public cloud**, was run on Windows, and needs PowerShell 7. Azure Government, Azure operated by 21Vianet, macOS and Linux were not tested.
- **The region snippet uses a preview API** (`fetchOfferings`, `2026-09-01-preview`), so its shape can change.
- **Sample content can change.** The Fabric retail data is downloaded from a Microsoft repository's `main` branch during deployment; the smoke test fails with a clear message if the numbers change.

## [1.0.0] - 2026-12-18

First release.

### Added

| Area | What shipped |
|---|---|
| Documentation | A README and 13 numbered pages: architecture, prerequisites, running the demo, testing, troubleshooting, one page for each of the four IQs, working together, a presenter walkthrough, a configuration reference and a live-demo data guide |
| Diagrams | 18 draw.io diagrams with exported PNGs, built with official Microsoft icons and status badges |
| Live demo data | A guide to the public sample data and deployment steps that Microsoft publishes for live segments (IQ Deep Dive and IQ Series): what each deploys, the prerequisites, mailbox seeding, run order, cleanup and caveats. The pattern still ships no data and deploys nothing itself |
| Click-through | An offline, ten-step page in `samples/click-through/` that answers one synthetic business question with all four IQs. It supports keyboard navigation, deep links to a step, speaker notes and a reset |
| Checks | A documentation visual lint, configuration checks, a click-through contract test and an end-to-end test that retargets the page to a second, unrelated scenario |
| Icons | A folder of the icons the pattern uses, with a [source and terms catalog](./docs/assets/icons/README.md) |

### Verification

Every product claim was checked on 2026-12-18 against the Microsoft Learn page, product site or announcement it cites. A second, independent pass then audited the claims. The findings were corrected before release:

- A blanket claim that every IQ trims results to the signed-in user was replaced with a statement for each IQ. Work IQ is user-scoped. Fabric data agents run as the requesting user, and operations agents use their creator's permissions. Foundry IQ needs configured ACLs and the user token.
- The Microsoft Foundry project and a model deployment are now described as needed only to connect agents and for model-assisted retrieval. A knowledge base can be created without a model.
- A named Web IQ scope is described as filtering only Web and News results.
- "No citation URLs" for remote Foundry IQ sources is no longer written as "no citations", because the Web source returns cited summaries.
- General availability of REST, MCP and SDK access for Web IQ is limited to the core APIs. The Commerce API is in private preview.
- Quotations were restored to Microsoft's wording.

### Source conflicts

The sources disagree in places. The pattern quotes status for each access path, with the date it was read, and treats the reference page as the contract.

| Topic | What the sources say | How the pattern handles it |
|---|---|---|
| Number of IQs | The hub, the Build and Ignite 2026 posts and the Fabric IQ overview list four. The Foundry IQ concept page, updated 2026-11-17, still says "three IQ workloads" | Counts four and notes the older wording |
| Work IQ `retrieve` | The Ignite 2026 post calls it generally available. The reference page, updated 2026-11-20, says "available in public preview" | Follows the reference page and flags the difference |
| Business Applications in Work IQ | The Ignite 2026 post calls it generally available. The documentation page lists Dynamics 365 ERP as preview | Flags the difference |
| Web IQ eligibility | The Ignite 2026 post says "now available to every Azure customer, with no waitlist". The Web IQ site says "currently available in limited access to select enterprise customers". The Web IQ FAQ says passages work for every application and full-document formats need full document access, and the IQ Deep Dive README still describes a private preview with an assigned key | Warns readers to confirm eligibility before a live segment |
| Work IQ tool count | Pages give different counts | States no count |
| Harness name | Older pages say "GitHub Copilot harness". Current Copilot Studio pages say Microsoft Copilot harness | Uses the current name and notes the older one |

### Known gaps

- The pattern is documentation and an offline click-through. It has not been run against a live tenant, and every status is as read on 2026-12-18. Statuses change, especially for previews.
- No regional availability matrix for Work IQ was found. The docs tell readers to verify availability for their own tenant.
- The click-through was checked in Microsoft Edge only. It uses `color-mix`, which needs Chromium 111 or later.
- The figures in the click-through, such as the $5,000 approval threshold and the 5% service credit, are illustrative.
- The icon sets used here include a Foundry IQ icon but none for Work IQ, Fabric IQ, Web IQ or Microsoft IQ. Neighbouring product icons and a neutral globe act as visual cues, as the [icon catalog](./docs/assets/icons/README.md) explains.
- The sample repositories described in `docs/13-live-demo-data.md` (replaced in 1.1.0 by the live deployment page) were read, not deployed. Their steps can change, and IQ Series was updated on the day it was read.

*Last updated: 2026-12-21*
