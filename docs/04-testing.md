[README](../README.md) › [Documentation map](../README.md#documentation-map) › 04 Testing

# 04 - Testing: automated checks, live results and your own checks

<p>
<img src="./assets/icons/gear.svg" width="40" alt="Automated checks"/>&nbsp;
<img src="./assets/icons/file.svg" width="40" alt="Click-through page"/>&nbsp;
<img src="./assets/icons/folder.svg" width="40" alt="Diagrams"/>&nbsp;
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>
</p>

![Live-tested: all four IQs](./assets/badges/live-tested-iqs.svg) ![Offline](./assets/badges/offline.svg) ![Microsoft sample data](./assets/badges/sample-data.svg)

This page lists the checks that protect this pattern, records what the live smoke test returned against a real tenant (the one-command deployment on 2026-12-21, then a full run on 2026-12-22 that also exercised Work IQ and Web IQ), and gives you prepared prompts for the checks that need a person. All four IQs answered live: Foundry IQ, the Fabric lakehouse data, the Fabric ontology, Work IQ and Web IQ passed, and the Fabric data agent passed on two of its three data sources. Later that day Work IQ ran out of credits, which this page records too. Anything that is not shown here as live-tested is a checklist for you, not a result.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | Automated | Scenario schema, offline and reusability guards, a retarget test, configuration coverage, tests for the deployment scripts, a guard that keeps identifiers out of Git, and a visual lint for the docs. |
| <img src="./assets/icons/folder.svg" width="24" alt=""/> | Diagrams | Every `.drawio` has a fresh, reviewed PNG; `python scripts/export_diagrams.py docs/assets --check` fails on a stale one. |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | Live smoke test | `./scripts/live/live-demo.ps1 -Action Test` against a deployment. On 2026-12-22, with `-RequireWorkIQ -RequireWebIQ`: 17 passed, 0 failed, 0 skipped, 1 known gap. |
| <img src="./assets/icons/alerts.svg" width="24" alt=""/> | Your checks | Work IQ and Web IQ need a sign-in, a billing plan and a key that only you can create, and the Fabric ontology needs a tenant setting. Each has a prompt, an expected result and a pass or fail rule below. |

## Test layers

[![Testing matrix](./assets/testing-matrix.png)](./assets/testing-matrix.png)

<sub>Editable source: [`assets/testing-matrix.drawio`](./assets/testing-matrix.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Layer | Command | What it proves |
|---|---|---|
| Scenario and click-through | `uv run --with pytest pytest tests/test_click_through.py -q` | The scenario parses and every reference resolves; the shared code has no example-domain words; the page makes no network calls; a different domain renders with nothing left over from the example |
| Configuration coverage | `uv run --with pytest pytest tests/test_configuration.py -q` | Every key, option and environment variable is documented in [12](./12-configuration-reference.md) |
| Deployment scripts | `uv run --with pytest pytest tests/test_live_scripts.py -q` | The sources are pinned to full commits of public Microsoft repositories; the wrapper parses, masks identifiers in `-Action Plan`, applies the documented defaults and rejects invalid settings; the Work IQ and Web IQ actions do what they say; the smoke test passes right numbers and fails wrong numbers and empty answers, for all four IQs; the expected values match the click-through story |
| Lanes and live app | `uv run --with pytest pytest tests/test_iq_lanes.py tests/test_live_app.py -q` | Each IQ call is shaped as Microsoft documents it and each failure maps to a lane state the presenter can act on; the Work IQ sign-in issues a token only after a saved sign-in and asks again when it no longer works; the answer keeps only citations that exist; the server refuses other hosts, other pages and oversized bodies, shows what is ready without ever returning a key, cannot share its port with a second copy, and serves a different scenario without a code change; the page never turns service text into markup |
| Public safety | `uv run --with pytest pytest tests/test_public_safety.py -q` | No tenant, subscription or user identifier and no machine path in any committed file, and local state and downloads stay out of Git |
| Doc visuals | `python scripts/lint_doc_visuals.py --strict` | Every page has icons, badges where status appears, a diagram, callouts, working links and anchors, and a footer |
| Diagram freshness | `python scripts/export_diagrams.py docs/assets --check` | No PNG is missing or older than its `.drawio` |
| Everything offline | `uv run --with pytest pytest -q` | All test files together; none of them needs a tenant |
| Live smoke test | `./scripts/live/live-demo.ps1 -Action Test` | Needs a deployment. Judges the live services against `expectations.json`; results [below](#live-validation) |

Without `uv`, install the test runner once (`pip install pytest`) and replace `uv run --with pytest pytest` with `python -m pytest`.

> [!NOTE]
> The retarget test needs Node.js. It renders every click-through step with a fixture scenario for a different domain and fails if any example-domain word survives. Without Node.js that one test is skipped and says so.

## What the click-through tests guard

| Guard | Failure it catches |
|---|---|
| Schema | A step, plan item or evidence card that points at something that does not exist |
| Citations | A citation chip with no matching evidence |
| Icons | A scenario that names an icon file that is not in `docs/assets/icons` |
| Offline | An accidental `http` reference, import or web font in the page code |
| Reusability | Example-domain words leaking into the shared engine, styles or page |
| Retarget | A second domain that still shows the first domain's wording |

## Live validation

![Live-tested: all four IQs](./assets/badges/live-tested-iqs.svg)

On 2026-12-21 the one-command deployment ([13](./13-live-deployment.md)) was run against a demo tenant in `swedencentral`, with Azure AI Search Basic, an existing Fabric F4 capacity and the sources pinned as in `upstream.lock.json`. The resource group and the Fabric workspace had been deleted beforehand. The run needed three provisioning passes and ended with exit code `0`. Then `-Action Test -RequireFabricIQ` was run against it, with nothing edited in between. On 2026-12-22 the Work IQ app and the Web IQ account were created, the tenant's user signed in to Work IQ, sent the three seed emails and made a Web IQ key, and `-Action Test -RequireWorkIQ -RequireWebIQ` was run on the same deployment: the image and the rows below are from that run, and every Foundry IQ and Fabric IQ check had the same outcome as the day before. Each row below is a result, not a checklist. An earlier run, on 2026-12-18, had the ontology tenant setting switched off: six checks passed and the four ontology checks were blocked.

[![Live validation result: 17 passed, 0 failed, 1 known gap, 0 not run](./assets/evidence/live-validation.png)](./assets/evidence/live-validation.png)

<sub>Identifiers are redacted. The image is rendered from the report the smoke test writes; reproduce it with `./scripts/live/live-demo.ps1 -Action Test`.</sub>

| IQ | Checks | Result | What it proves |
|---|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | `FOUNDRY-1` to `FOUNDRY-3` | ✅ 3 of 3 passed | The HR knowledge base exposes the `knowledge_base_retrieve` tool; a role question returns the Chief Operating Officer from the sample role library; the NASA knowledge base returns passages with their citations |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ, lakehouse data | `FABRIC-LH-1` to `FABRIC-LH-3` | ✅ 3 of 3 passed | The lakehouse holds eleven Delta tables; the hammer stock is Seattle 30 and Tacoma 106 with no row for three stores; the suppliers' lead times are 12 and 3 days |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ, ontology ![Preview](./assets/badges/preview.svg) | `FABRIC-0` to `FABRIC-4` | ✅ 5 of 5 passed | The ontology endpoint lists `ask_ontology`, `list_ontology_entities` and `list_ontology_rules`; the entity types Store, Inventory, Product, Supplier and Category exist; the hammer stock (Seattle 30, Tacoma 106), the missing Bellevue row and the supplier lead times (12 and 3 days) come back in natural language |
| <img src="./assets/icons/fabric-data-agent.svg" width="20" alt=""/> Fabric IQ, data agent ![Preview](./assets/badges/preview.svg) | `FABRIC-AGENT-1` to `FABRIC-AGENT-3` | ✅ 2 of 3 passed, ⚠️ 1 known gap | The agent answers from its web analytics semantic model (revenue 126,956.69, conversion rate 12.25%) and from its review graph (Battery life, Durability and Ease of use lead with 16 mentions). It reports its ontology source as unavailable, so the stock question is a warning. See [the data agent and its ontology source](#the-data-agent-and-its-ontology-source) |
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | `WORK-1`, `WORK-2` | ✅ 2 of 2 passed | The gateway lists its tools for the signed-in user, including `ask`, and Work IQ answered the question about the seed emails in about 33 seconds. The check needs the hammer and either Seattle or "out of stock" in the answer. Later the same day the credits ran out ([Work IQ credits](./13-live-deployment.md#work-iq-credits)) |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | `WEB-1`, `WEB-2` | ✅ 2 of 2 passed | A web search and a news search each returned three results, and every result carried a URL, so an answer can cite it |

### How Work IQ and Web IQ were set up and tested

On 2026-12-22 the setup actions ran against the demo tenant and each IQ's real endpoint was called with a deliberately invalid credential. Then, with a sign-in, the seed emails and a key in place, the full test and the live app ran. The invalid-credential calls show that the request shape and the status handling are right; the later runs show the IQs answering.

| What was run | Result | What the lane says |
|---|---|---|
| `-Action WorkIqSetup` | Created the single-tenant Microsoft Entra app and granted tenant-wide consent for the `WorkIQAgent.Ask` permission | n/a: setup, not a call |
| `-Action WebIqSetup` | Registered the `Microsoft.WebIQ` provider and created the account (kind `WebIQ.Grounding`, SKU `G3`, location `global`); it reached `Succeeded` | n/a: setup, not a call |
| The Work IQ gateway, with an invalid token | HTTP 401 `InvalidAuthenticationToken` | **Sign in needed** |
| A Web IQ search, with an invalid key | HTTP 401 `AuthInvalidApiKey` | **Blocked**, with Web IQ's own message |
| The steps only a person can do: `-Action SignIn`, the three seed emails, the key from the Web IQ Developer Portal and `-Action WebIqKey` | The sign-in was saved, the emails were in the Inbox, and the key was checked with one search before it was saved | n/a: setup, not a call |
| `-Action Test -RequireWorkIQ -RequireWebIQ` | 17 passed, 1 known gap, 0 failed and 0 skipped. The strict flags would have failed the run on a skip | Every row **PASS** apart from the known gap |
| The live app's story, later the same day | Fabric IQ, Foundry IQ and Web IQ answered live and the model wrote one cited answer (38 seconds in all). Work IQ answered with its credit-quota error | **Blocked**, with the fix |

> [!WARNING]
> **Work IQ ran out of credits during testing.** The full run passed both Work IQ checks. Later that day, after more questions in the live app and in the smoke test, Work IQ answered with its credit-quota error. `WORK-1` kept passing and `WORK-2` failed within a few seconds with the fix, and the live app's lane said **Blocked**. Microsoft documents the error (`QuotaExhausted`) and who can fix it, and [13 - Work IQ credits](./13-live-deployment.md#work-iq-credits) lists the fixes. The 17-pass image above is from the run before it, so the live app's screenshots in [14](./14-live-app.md#the-page-region-by-region) show the blocked lane.

### The data agent and its ontology source

> [!WARNING]
> **One gap remains, and it is in the sample, not in a tenant setting.** The data agent that Microsoft's sample publishes has three data sources: a review graph, a web analytics semantic model and the ontology. On 2026-12-21 it answered correctly from the first two. For the stock question it said its ontology source was "currently unavailable", while the ontology answered the same question correctly on its own endpoint (`FABRIC-2`). `FABRIC-AGENT-3` therefore reports a warning that carries the note from `expectations.json`. If a later sample revision or a service change closes the gap, the check passes without an edit.

| What was tried | Result |
|---|---|
| Wait: Microsoft Learn says the ontology context refreshes about every 10 minutes ([source](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ontology-sources)) | Still unavailable more than an hour after the ontology was created |
| Publish the agent again (the second `Deploy` did this) | Still unavailable |
| Ask questions that need only the graph or the semantic model | Correct answers, so the agent, its Copilot setting, its identity and its endpoint work |
| Switch the agent to the preview runtime ![Preview](./assets/badges/preview.svg), which Microsoft lists as adding "Ontology as context" ([source](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-runtime)), and publish | The message changed from "unavailable" to "unreachable", but the answer did not. Switched back |
| Refresh the lakehouse's SQL analytics endpoint metadata | All eleven tables were already synced; no change |

The likely reason is how the ontology gets attached, which is a conclusion from the evidence and not a confirmed cause. Microsoft's published data agent definition lists lakehouse, warehouse, Eventhouse, semantic model, graph and mirrored database sources, but not ontology ([definition schema](https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/data-agent-definition)). The sample attaches the ontology through a separate part of the agent's item definition because, as its script notes, the data sources API blocks ontologies. Microsoft Learn describes adding an ontology to an agent in the Fabric portal; whether the item-definition route is supported is not documented.

- **For ontology answers, use the ontology's own endpoint** (`FABRIC-1` to `FABRIC-4`). The data agent answers from the graph and the semantic model.
- **To put the ontology behind the agent**, add it in the Fabric portal as [Microsoft Learn](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ontology-sources) describes, then ask the agent the `FABRIC-AGENT-3` question. This pattern has not tested that route.
- **Report it to the sample's maintainers** with the evidence above: they own the definition the agent is built from.

> [!NOTE]
> **What a pass means.** The smoke test calls each service with your own azd identity: the knowledge base's MCP endpoint, the Fabric REST API, OneLake, the ontology's MCP endpoint and the data agent's MCP endpoint. Work IQ is called with your own sign-in through the Work IQ app, and Web IQ with your key. A pass proves the services hold and return the expected sample content. It does not prove user-level trimming or latency. The ontology tool names (`ask_ontology`, `list_ontology_entities`) come from Microsoft's sample notebooks and the data agent's tool is named `DataAgent_` plus the agent's name, so the test looks them up at run time instead of assuming them. The two agent answers are model-written, so the checks look for the facts and not for exact wording.

### Re-run it yourself

```powershell
./scripts/live/live-demo.ps1 -Action Test                       # all checks; exit code 0 when none fail
./scripts/live/live-demo.ps1 -Action Test -RequireFabricIQ      # also fail when a Fabric IQ check could not run
./scripts/live/live-demo.ps1 -Action Test -RequireWorkIQ -RequireWebIQ   # also fail when Work IQ or Web IQ did not really answer
./scripts/live/live-demo.ps1 -Action Test -Only work            # one area: all, foundry, fabric, work or web
Get-Content .upstream/smoke-test-report.json                    # the machine-readable result
```

A check is **skipped** when its prerequisite is missing (a setting, a preview feature that is off, a paused Fabric capacity, no Work IQ sign-in or no Web IQ key), and the row names the reason. It **fails** only when a service answers with the wrong content or refuses a call that was set up. A check that carries a known gap becomes a **warning** instead, and so does `WORK-2` when Work IQ answers but the seed emails are not in the mailbox yet. With `-RequireFabricIQ`, `-RequireWorkIQ` or `-RequireWebIQ`, a skipped check of that IQ fails as well. All options, the settings the test reads and the expectations file are in [12](./12-configuration-reference.md#live-deployment).

### What the live run found

Running against a real tenant exposed defects that the offline checks could not. All are fixed in the scripts, and each is in the [change log](../CHANGELOG.md) and in [05 - Troubleshooting](./05-troubleshooting.md#live-deployment).

| Finding | Effect | What the scripts do now |
|---|---|---|
| The sample's post-provision hook carries on after a failed step | `azd provision` exits 0 with Fabric items missing, or with the toolbox not finished | Reads the failed scripts from the hook's output, checks that every Fabric identifier exists, and retries up to four passes while a step can still make progress |
| Foundry answers the toolbox step with 404 (`Project not found`, then `Subdomain does not map to a resource`) for about half an hour after a redeploy | The toolbox script fails, although the project exists. It cleared on its own about 30 to 35 minutes after the project was created, in two redeploys; the second deleted nothing in between. The first deployment did not hit it | Retries it with the other steps, and the last pass of a long deployment usually clears it. If it still fails, the script reports it once, exits 2 and stops retrying. Only hosted agents use the toolbox, and this pattern does not deploy them, so the demo is unaffected |
| The pinned Fabric SDK raises `KeyError` on a synchronous lakehouse create | The lakehouse exists, but the step crashes | The next pass takes the "already exists" path and continues |
| The sample's Bicep outputs overwrite the capacity settings with empty values | An existing capacity is not used | Creates or reuses the workspace itself and merges the settings back |
| Your package index differs from the one in the sample's lock file | `uv sync --locked` fails | Re-locks against your index with identical versions, then verifies |
| Some Windows on ARM machines lack a wheel for a dependency | The Python environment cannot be built | Picks an x64 interpreter automatically |
| A tenant setting is off | The ontology cannot be created and retries only waste time. A deployment used to find out only after about 30 minutes | `Check -ProbeFabricIQ` and `Deploy` create and delete a throwaway ontology and data agent first, and say what Fabric answered. With `-RequireFabricIQ`, `Deploy` stops before provisioning. Without it, `Deploy` stops after one pass, finishes the rest, exits 2 and names the setting |
| The ontology rejects a hyphen in an item name | The first run of the new probe got `400 InvalidInput: DisplayName is Invalid for ArtifactType`, which would have hidden whether the setting is on | Probe items use letters and digits only, and an unexpected answer is shown as the sentence Fabric gave |
| Identifiers of a deleted workspace stayed in the sample's `.env` | After a teardown and a redeploy, the sample's scripts trusted the identifiers of items that no longer existed, and the completeness check could pass without them | `Deploy` removes the Fabric item identifiers that belong to another workspace before it provisions, and `Teardown` removes them after it deletes the workspace |
| The data agent cannot use its ontology source | The agent answers from its graph and semantic model, but reports the ontology as unavailable | The check carries a known gap and is a warning; see [the data agent and its ontology source](#the-data-agent-and-its-ontology-source) |
| The lakehouse lists only some of its tables for a while after a Fabric capacity resumes | `FABRIC-LH-1` failed with `missing: stores` when `Test` ran right after `Resume`, although OneLake held all eleven table folders and the check passed minutes later. Seen after a three-day pause (nine of eleven tables listed) and after a 20-second pause (eight of eleven, complete about nine seconds later) | The smoke test lists the tables again every five seconds, for up to three minutes (`--table-wait`), and fails only if one is still missing after that |
| A paused Fabric capacity made the lakehouse checks fail | With the capacity paused, `Test` reported three failures (`could not list lakehouses`, 404) although the capacity was only switched off: Fabric answers the lakehouse calls with the error code `CapacityNotActive`. The script had already said the checks would be skipped | The lakehouse checks, and the ontology checks when an ontology exists, are skipped with "the Fabric capacity is not running". Any other error still fails |
| The table check matched names as substrings | `suppliers` counted as found when only `product_suppliers` was listed, so a missing table could pass, and the wait for a complete listing could end early | Each expected table must be listed under exactly that name, ignoring case |
| Work IQ reports a used-up credit quota as an ordinary reply that carries an error | The live app showed a generic **Error** with the gateway's own sentence, which gave no hint that an administrator can fix it. The smoke test shares that lane code | The lane and `WORK-2` recognise the quota error, in the wording the gateway sent and the wording Microsoft documents, and report **Blocked** with what a billing administrator has to restore ([13](./13-live-deployment.md#work-iq-credits)) |
| The live app answered a refused request without reading its body | On Windows, 8 of 600 refused POSTs (about one in seventy-five) reached the caller as a connection reset instead of the 403. The refusal itself held: no refused request ran anything | The server reads and drops the body before it answers, and a test checks that it does. After the change, 1,800 refused requests all got the 403 |

## Checks for your own tenant

The live run used Microsoft's sample data. These prompts repeat its checks on **your** data and cover the lanes the run could not exercise. Each table says what the run already proved and what is still yours to prove. Tick a row only when you have seen the evidence on screen.

### Foundry IQ

| Prompt | Expected result | Pass when |
|---|---|---|
| "Which job roles are responsible for inventory strategy and budget oversight?" against the HR knowledge base | The role-library passage for the Chief Operating Officer | ✅ Passed live on 2026-12-18 and 2026-12-21 (`FOUNDRY-2`) |
| "What does our `<policy>` say about `<topic>`?" against your own knowledge base | A passage with a citation | The citation resolves to the right document |
| Ask as a user who should not see that document | The passage is absent | Trimming works end to end, including with the user token passed through. Not covered by the live run |

### Fabric IQ

| Prompt | Expected result | Pass when |
|---|---|---|
| "How many Professional Claw Hammers are available at each store?" against the lakehouse data | Seattle 30, Tacoma 106, Everett 72, Spokane 48, Online 78, and no row for Bellevue, Redmond and Kirkland | ✅ Passed live on 2026-12-18 and 2026-12-21 (`FABRIC-LH-2`) |
| The same question through the ontology (the sample's `ask_ontology` tool) | The same numbers, with the business meaning the ontology defines | ✅ Passed live on 2026-12-21 (`FABRIC-2`) |
| The same question through the data agent | The same numbers | ⚠️ Known gap on 2026-12-21: the agent reported its ontology source as unavailable (`FABRIC-AGENT-3`) |
| "How many `<items>` are available at each `<location>` right now?" against your semantic model or ontology | Live values with the business meaning you defined | The numbers match the source report |
| Repeat through the generally available Fabric IQ MCP and then through an ontology path | Both answer, or you see which path is missing | You can state which path answered and its status |

### Work IQ

Everything here needs the setup in [13](./13-live-deployment.md#set-up-work-iq): the Work IQ app, a billing plan, your sign-in and the three emails. Once it is in place, `./scripts/live/live-demo.ps1 -Action Test -Only work -RequireWorkIQ` runs the first row for you. Every Work IQ question spends credits, so leave room in the policy for your rehearsals ([13 - Work IQ credits](./13-live-deployment.md#work-iq-credits)).

| Prompt | Expected result | Pass when |
|---|---|---|
| "Check my recent emails for messages about the Professional Claw Hammer" after you seed the three sample emails ([13](./13-live-deployment.md#seed-the-work-iq-mailbox)) | An answer that cites the three colleagues' emails | ✅ Passed on 2026-12-22 (`WORK-2` looks for the hammer and for Seattle or "out of stock"). Open each cited item yourself to confirm that all three emails are covered |
| The same question in the live app's Work IQ lane ([14](./14-live-app.md)) | The same answer, shown with its evidence card | The lane says **Answered** and the answer names the colleagues' requests |
| Ask the same question as a colleague who cannot see that mail | No answer, or an answer without it | The result follows the colleague's access, not yours |

### Web IQ

Everything here needs the setup in [13](./13-live-deployment.md#set-up-web-iq): the account, the portal steps and the key. Then `./scripts/live/live-demo.ps1 -Action Test -Only web -RequireWebIQ` runs the first two rows for you.

| Prompt | Expected result | Pass when |
|---|---|---|
| A web search and a news search for a current topic (`WEB-1`, `WEB-2`) | Ranked results, each with a title, a URL and a time | ✅ Passed on 2026-12-22 (three results each, every one with a URL). Check that the timestamps are recent and the URLs resolve |
| "What is the latest news about `<a current topic>`?" in the live app's Web IQ lane | The same kind of results, shown as evidence cards that the answer can cite | The lane says **Answered** and each card links to a page that exists |
| Call the same query twice with different scopes | Different Web or News result sets | A named scope filters Web and News results as configured; it does not filter other answer types |

> [!IMPORTANT]
> An empty answer is not a failure by itself. Work IQ results follow the signed-in user, Fabric data agents run as the requesting user, and Foundry IQ trims only when ACLs and the user token are in place; Work IQ is also billed per use, so it needs billing and a spending policy. [05 - Troubleshooting](./05-troubleshooting.md) gives the order in which to check.

## Regression checklist

Run this after you edit a doc, a diagram or the scenario.

- [ ] `python scripts/lint_doc_visuals.py --strict` reports 0 errors and 0 warnings.
- [ ] `python scripts/export_diagrams.py docs/assets --check` reports no stale PNG.
- [ ] `uv run --with pytest pytest -q` passes.
- [ ] You looked at every changed PNG: no clipped text, no edge crossing a label, no blank icon box.
- [ ] You opened the README and two deep-dive pages in a Markdown preview and the icons, badges and alerts render.
- [ ] Every status you quote still matches its source page, and the page date in the doc is current.
- [ ] After you change a pinned commit, `expectations.json` or a number in the click-through, you deployed and ran `-Action Test`, and the date in [Live validation](#live-validation) matches that run.

| When you change | Re-run |
|---|---|
| A doc | Visual lint |
| A `.drawio` | Export, then look at the PNG |
| `scenario.js` | Click-through tests, then step through the page |
| A script option or the template | Configuration coverage |
| `upstream.lock.json` or `expectations.json` | The deployment-script tests, then `-Action Deploy` and `-Action Test` |
| The wrapper or the smoke test | The deployment-script tests and the public-safety guard, then `-Action Plan` |
| The live app, a lane or `scenario.json` | The lane and live-app tests, then start `-Action App` and run the story |

---

Next: [05 - Troubleshooting](./05-troubleshooting.md) →

*Last updated: 2026-12-22*
