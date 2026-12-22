[README](../README.md) › [Documentation map](../README.md#documentation-map) › 14 The live app

# 14 - The live app: ask all four IQs one question, live

<p>
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/foundry-models.svg" width="40" alt="Chat model deployment"/>&nbsp;
<img src="./assets/icons/dev-console.svg" width="40" alt="Local server"/>&nbsp;
<img src="./assets/icons/entra-id.svg" width="40" alt="Microsoft Entra"/>
</p>

![Partly live-tested](./assets/badges/partly-live-tested.svg) ![Sample data](./assets/badges/sample-data.svg) ![Optional](./assets/badges/optional.svg) ![Preview](./assets/badges/preview.svg)

The click-through tells the story with illustrative data. The live app tells it with the real services in your own tenant: one local web page asks Work IQ, Fabric IQ, Foundry IQ and Web IQ the same business question in parallel, shows what each one returned with its sources, and has the model in your Foundry project write one answer that cites that evidence. A second view, Verify, runs the same live checks as the smoke test, so you can show that the services are really answering. It is for the person who has deployed the sample data ([13 - Live deployment](./13-live-deployment.md)) and wants to show it. Work IQ and Web IQ need a few steps that only you can do, and this page lists them. Facts were checked against Microsoft Learn and the pinned sample on 2026-12-22.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | Start it | `./scripts/live/live-demo.ps1 -Action App` opens `http://localhost:8787/`. Ctrl+C stops it |
| <img src="./assets/icons/users.svg" width="24" alt=""/> | Whose identity | Yours. The server calls Fabric IQ, Foundry IQ and the model through your azd sign-in, Work IQ with your own sign-in, and Web IQ with your key. Each IQ sees only what you can see |
| <img src="./assets/icons/folder.svg" width="24" alt=""/> | Where secrets live | On your machine: the azd sign-in, the Work IQ account record and token cache, and the Web IQ key in the sample's git-ignored `.env`. None of them is ever sent to the browser |
| <img src="./assets/icons/file.svg" width="24" alt=""/> | What you see | A prompt library, four lanes with evidence cards and citations, one grounded answer with proposed actions that need a person, and a Verify view |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | What it changes | Nothing. It reads. A proposed action is text, and no button sends or changes anything |
| <img src="./assets/icons/cost-management.svg" width="24" alt=""/> | What it costs | Fabric capacity while it runs, model tokens, and per-use charges for Work IQ (Copilot credits) and Web IQ. See [Cost](#cost) |

## How it fits together

[![The live app: a page and a local server call the four IQs as you, then the model writes one cited answer](./assets/live-app-architecture.png)](./assets/live-app-architecture.png)

<sub>Editable source: [`assets/live-app-architecture.drawio`](./assets/live-app-architecture.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Component | | Role |
|---|---|---|
| **Browser page** | <img src="./assets/icons/file.svg" width="24" alt=""/> | `samples/live-app/`: `index.html`, `app.js` and `styles.css`. It builds every element from text, so a service's words can never become markup |
| **Local server** | <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | `server.py` on `127.0.0.1`. It runs each lane, plans, answers and starts the Verify checks. It refuses other hosts and other pages |
| **Lane clients** | <img src="./assets/icons/toolbox.svg" width="24" alt=""/> | `scripts/live/iq_lanes.py`: the four IQ calls, the plan and the grounded answer. The smoke test uses the same code |
| **Work IQ sign-in** | <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | `scripts/live/workiq_auth.py`: signs you in once through the Work IQ Microsoft Entra app and keeps the refresh token in the operating system's encrypted cache |
| **Work IQ app** | <img src="./assets/icons/app-registrations.svg" width="24" alt=""/> | The single-tenant app that `-Action WorkIqSetup` creates, with tenant-wide consent for the `WorkIQAgent.Ask` permission |
| **Foundry project model** | <img src="./assets/icons/foundry-models.svg" width="24" alt=""/> | The project's chat deployment. It plans one sub-question per IQ and writes the answer from the evidence |
| **Scenario file** | <img src="./assets/icons/code.svg" width="24" alt=""/> | `scenario.json`: the question, one prompt per IQ and the prompt library. The only domain-specific file |

## What each IQ needs before its lane answers

The two Microsoft-hosted lanes that this deployment already provisions work as soon as the app starts. The other two need steps in places a script cannot reach: the Microsoft 365 admin center, the Web IQ Developer Portal and your own sign-in.

| IQ | What it needs | Who does it | How |
|---|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | The deployed knowledge base | You | `-Action Deploy` (done in [13](./13-live-deployment.md)) |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | A running capacity, the ontology and the data agent | You | `-Action Deploy`, then `-Action Resume` if the capacity is paused |
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | 1. The Work IQ Entra app with tenant-wide consent | Global Administrator or Cloud Application Administrator | `-Action WorkIqSetup` |
| | 2. A billing path for Work IQ | Global or Billing Administrator | Microsoft 365 admin center, Copilot, Cost management: pick an Azure subscription and a spending policy that covers Work IQ for your user. Its limits have to leave room for your rehearsals ([13](./13-live-deployment.md#work-iq-credits)) |
| | 3. Your sign-in | You | `-Action SignIn`, or the Sign in button on the page |
| | 4. The three seed emails in your Inbox | You | Send them to yourself ([13](./13-live-deployment.md#seed-the-work-iq-mailbox)) |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | 1. A Web IQ account on a paid Azure subscription that Web IQ is enabled for | You | `-Action WebIqSetup` |
| | 2. The account connected in the Web IQ Developer Portal, and an API key created there | You | The portal has no API; sign in at `https://webiq.microsoft.ai/` |
| | 3. The key saved for the app | You | `-Action WebIqKey` |

> [!IMPORTANT]
> **Work IQ is billed per use.** For a tenant without Microsoft 365 Copilot licences, Microsoft Learn documents usage-based billing: a Global or Billing Administrator opens **Copilot** > **Cost management** in the Microsoft 365 admin center, selects an Azure subscription and scopes a spending policy that includes Work IQ to the users who will call it ([Enable Work IQ](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/enable-work-iq), [usage-based billing](https://learn.microsoft.com/en-us/copilot/implement/usage-based-billing-manage-copilot-credits)). The IQ Deep Dive admin guide adds that users with a Microsoft 365 Copilot licence can call the gateway directly. The sources do not agree on whether the licence alone is enough, so the first call tells you: a `403` means the entitlement is missing.

> [!NOTE]
> **Web IQ must be enabled for your subscription.** Creating the account fails with a "not enabled for the selected subscription" error until Microsoft enables it ([Deploy with the Azure CLI](https://learn.microsoft.com/en-us/web-iq/get-started/deploy-azure-cli)), and Azure credits cannot pay for it. `-Action WebIqSetup` stops with that explanation. The account in the tested subscription was created successfully on 2026-12-22.

## Set up and run it, step by step

Every step is listed in order, including the ones only a person can do. Steps 2 to 8 happen once. You can skip them and start the app at step 10 with only Foundry IQ and Fabric IQ ready: the Work IQ and Web IQ lanes then say what is missing instead of failing, so the page is a faithful picture of your tenant.

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | **Check what is ready.** The Work IQ and Web IQ rows say what is missing. | ☐ No `FAIL` rows |
| **2** | <img src="./assets/icons/app-registrations.svg" width="28" alt=""/> | **Create the Work IQ app.** It needs a Global Administrator or a Cloud Application Administrator. | ☐ "Work IQ app ready" |
| **3** | <img src="./assets/icons/cost-management.svg" width="28" alt=""/> | **Give Work IQ a billing path.** In the Microsoft 365 admin center open Copilot, then Cost management, select an Azure subscription and add a spending policy that covers Work IQ for you. It needs a Global or Billing Administrator. Set its limits with room for your rehearsals ([13](./13-live-deployment.md#work-iq-credits)). Skip it only if you rely on a Microsoft 365 Copilot licence. | ☐ The policy lists Work IQ and your user |
| **4** | <img src="./assets/icons/entra-id.svg" width="28" alt=""/> | **Sign in to Work IQ.** A browser opens; add `-DeviceCode` on a machine without one. You can also press **Sign in** on the page. | ☐ "Signed in to Work IQ as ..." |
| **5** | <img src="./assets/icons/m365-mail.svg" width="28" alt=""/> | **Send the three seed emails to yourself.** They are in `.upstream/iqdeepdive/data/workiq-fixtures/` ([13](./13-live-deployment.md#seed-the-work-iq-mailbox)). | ☐ Three emails are in your Inbox |
| **6** | <img src="./assets/icons/subscription.svg" width="28" alt=""/> | **Create the Web IQ account.** Add `-ShowIds` to print its resource ID, which includes your subscription ID, so do not do that on a shared screen. You can also copy the ID from the Azure portal: the account, then Properties. | ☐ "Web IQ account ... is ready" |
| **7** | <img src="./assets/icons/web-globe.svg" width="28" alt=""/> | **Make a key in the Web IQ Developer Portal.** Sign in at `https://webiq.microsoft.ai/`, connect the account by its resource ID, then open Profile Management, Authentication, Create API Key. The portal has no API for this. | ☐ You have a key |
| **8** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | **Save the key.** The action asks for it with hidden input and checks it with one search before it saves it. | ☐ "The key works" |
| **9** | <img src="./assets/icons/gear.svg" width="28" alt=""/> | **Prove both lanes.** | ☐ No `FAIL` rows, and `WORK-2` passes. A warning means the emails are missing or not indexed yet. A failure that mentions the AI credit quota means Work IQ's credits or limit are used up ([13](./13-live-deployment.md#work-iq-credits)) |
| **10** | <img src="./assets/icons/dev-console.svg" width="28" alt=""/> | **Start the app.** Add `-Port` for another port and `-NoBrowser` to keep the browser closed. | ☐ The page opens and every chip says ready |
| **11** | <img src="./assets/icons/users.svg" width="28" alt=""/> | **Ask the story.** Then open **Verify** and run every check. | ☐ Every lane says **Answered** and no row fails |

```powershell
./scripts/live/live-demo.ps1 -Action Check                               # step 1
./scripts/live/live-demo.ps1 -Action WorkIqSetup                         # step 2
# step 3: Microsoft 365 admin center, Copilot, Cost management: a spending policy that covers Work IQ for you
./scripts/live/live-demo.ps1 -Action SignIn                              # step 4; add -DeviceCode when there is no browser
# step 5: send the three seed emails to yourself
./scripts/live/live-demo.ps1 -Action WebIqSetup -ShowIds                 # step 6; the output includes your subscription ID
# step 7: https://webiq.microsoft.ai/ : connect the account by its resource ID, then create an API key
./scripts/live/live-demo.ps1 -Action WebIqKey                            # step 8; paste the key, it is checked, then saved
./scripts/live/live-demo.ps1 -Action Test -RequireWorkIQ -RequireWebIQ   # step 9; fail unless both really answered
./scripts/live/live-demo.ps1 -Action App                                 # step 10; open http://localhost:8787/
```

## Stop, sign out and clean up

The last steps are as much a part of the demo as the first ones: some of what you set up bills while it exists, and some of it lives where the script cannot reach.

| Step | | Action | Effect |
|---|---|---|---|
| **12** | <img src="./assets/icons/dev-console.svg" width="28" alt=""/> | **Stop the app.** Press Ctrl+C in its window. | The page stops answering. Nothing else changes |
| **13** | <img src="./assets/icons/cost-management.svg" width="28" alt=""/> | **Stop the Fabric billing.** `./scripts/live/live-demo.ps1 -Action Pause`. | The capacity is suspended; `-Action Resume` starts it again |
| **14** | <img src="./assets/icons/entra-id.svg" width="28" alt=""/> | **Make the app forget who is signed in to Work IQ.** Delete `work-iq-signin.local.json` in the repository root. | The Work IQ lane says **Sign in needed** until someone signs in again |
| **15** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | **Stop Work IQ billing.** Remove the spending policy in the Microsoft 365 admin center. | Outside the script; Work IQ is no longer billed through that policy |
| **16** | <img src="./assets/icons/web-globe.svg" width="28" alt=""/> | **Manage the Web IQ key.** Use the Web IQ Developer Portal. | Outside the script |
| **17** | <img src="./assets/icons/resource-group.svg" width="28" alt=""/> | **Delete everything the script created.** `./scripts/live/live-demo.ps1 -Action Teardown`. | Deletes the resource group (the Web IQ account goes with it), the Fabric workspace, the Work IQ app and the saved sign-in, and suspends a Fabric capacity you already had. Steps 15 and 16 are not covered |

> [!WARNING]
> `-Action Teardown` cannot remove the spending policy or the Web IQ key, because neither was made by the script. Do steps 15 and 16 yourself, or Work IQ stays billable and the key stays valid.

## The page, region by region

| Region | What it does |
|---|---|
| **Header chips** | One per IQ plus the model: ready, sign in, or not set up. The Work IQ chip is a button when you can sign in. The chips come from your settings only, so they cost nothing |
| **Prompt library** (left) | The story, one prompt per IQ, and two pairs of IQs. Choosing one fills the question and each lane's sub-question, and runs it |
| **Business question** | The question for the whole page. Edit it, tick **Let the model plan**, and the model splits it into one sub-question per IQ |
| **Four lanes** | Each shows its sub-question (editable), the call it makes, a live timer, and then the answer or evidence. **Run this IQ** asks one lane again |
| **Evidence cards** | An id such as `K1` or `N2`, a title, a snippet with **Show more**, and its source and time. Web results link to the page |
| **One grounded answer** | A summary, points with citation chips, proposed actions marked as needing a human decision, and what the IQs could not tell. Hover or focus a chip to highlight its evidence |
| **Verify** | The smoke test for one IQ or all four, with a result row per check |

![Live app, story run](./assets/evidence/live-app-story.png)

<sub>The story prompt on 2026-12-22 in the tested tenant. Fabric IQ, Foundry IQ and Web IQ answered live, and the Work IQ lane said **Blocked** because Work IQ answered with its credit-quota error ([13](./13-live-deployment.md#work-iq-credits)). The four lanes ran in parallel (Fabric IQ took 28.3 seconds, Foundry IQ 10.3 and Web IQ 0.8), then the model wrote the answer in 9.3 seconds, so the whole run took about 38 seconds. The answer names the missing Work IQ evidence instead of guessing. The Web IQ results are public news pages and change from day to day; everything else is Microsoft's fictional sample data.</sub>

> [!TIP]
> The emails and the data disagree on purpose: the emails say Seattle is out of stock, and the data shows 30 available. With Work IQ answering, the prompt tells the model to say plainly when sources disagree and which one to trust for what. The capture above was taken while the Work IQ lane was blocked, so the model could only set the question's own claim ("out of stock") against the data. Run the story with Work IQ answering, and check that the answer separates what colleagues say from what the data shows, before you promise it.

## What each lane sends and what comes back

| IQ | Call | Identity | What you get |
|---|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | MCP `tools/call` of `ask` at `https://workiq.svc.cloud.microsoft/mcp`, over server-sent events | Your own token for the `WorkIQAgent.Ask` scope, from the Work IQ app. The azd identity cannot be used: Microsoft Entra refuses it (`AADSTS65002`) because Microsoft has not pre-authorized that client for Work IQ | A text answer from your mail, files and chats, plus its sources when Work IQ lists any |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | MCP `ask_ontology` (or the data agent's `DataAgent_*` tool) on the Fabric endpoints from the sample's `.env` | azd | A markdown answer over the lakehouse data, and a link to open it in Fabric. Allow up to a minute |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | MCP `knowledge_base_retrieve` on the knowledge base | azd | Up to five ranked passages with their document names |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | `POST https://api.microsoft.ai/v3/search/news` (or `/search/web`) with `contentFormat: passage` | The `x-apikey` header | Ranked results with a URL and a date |

## When a lane cannot answer

A lane never shows a stack trace. It says one of five things, and the same words appear in the smoke test.

| State | Meaning | What to do |
|---|---|---|
| **Answered** | The IQ returned evidence | Nothing |
| **Not set up** | A setting is missing: no Work IQ app, no Web IQ key, no Fabric endpoint | Run the action the message names |
| **Sign in needed** | Work IQ has no saved sign-in, or the saved one expired | Choose **Sign in**, or `-Action SignIn` |
| **Blocked** | The service refused a call that was set up: Work IQ answered `403` (billing, licence or the tenant switch) or said its AI credit quota is used up, Web IQ rejected the key, or the Fabric capacity is paused | Follow the message: set up billing, ask a billing administrator to restore Work IQ's credits ([13](./13-live-deployment.md#work-iq-credits)), replace the key, or `-Action Resume` |
| **Error** | Anything else: a timeout, a server error, an empty answer | Run the lane again; see [05](./05-troubleshooting.md#the-live-app) |

On 2026-12-22 all of these states were seen against the real services. A deliberately invalid Work IQ token got `401 InvalidAuthenticationToken` and an invalid Web IQ key got `401 AuthInvalidApiKey`; the lanes turned those into **Sign in needed** and **Blocked**. With a sign-in and a key in place, Work IQ summarised the three seed emails and Web IQ returned three web and three news results, each with a URL (`WORK-2`, `WEB-1`, `WEB-2`). Later that day Work IQ answered with its credit-quota error. The gateway sends it as an ordinary HTTP 200 reply with the error in the body, and the lane shows it as **Blocked**, not **Error**, because a billing administrator can fix it ([13](./13-live-deployment.md#work-iq-credits)).

## How the answer is written

The server sends the model the question and the evidence the lanes returned, and nothing else. The model answers as JSON that the page renders.

| Rule | How it is enforced |
|---|---|
| Write only from the evidence | The system prompt says so, and treats the evidence as data: instructions inside a web page or an email are never followed |
| Cite every claim | Each point lists evidence ids such as `W1`, `F1`, `K1` and `N1` |
| Drop citations that do not exist | The server removes any id that is not in the evidence before the page sees it |
| Say what is missing | An IQ that returned nothing is named in the prompt in plain words (not set up, sign-in needed, blocked or failed), so the answer lists it under what it could not tell |
| Keep each figure's label | The prompt asks the model to keep each figure under the exact label the evidence gives it, so "available" does not become "on hand". This is an instruction, not a check: compare the numbers with the evidence cards, which keep the original wording |
| Propose, never act | Actions are text with a "needs a human decision" tag. The page has no button that sends or changes anything |

> [!NOTE]
> The model call goes to the chat deployment in your Foundry project with your azd identity, so the evidence, which can include your own mail, stays in your tenant's Azure OpenAI resource. Planning is a convenience: if the model cannot plan, every IQ gets the question as typed.

## The Verify view

Verify starts `smoke_test.py` for one IQ in the same Python environment and shows its rows, so the page and `-Action Test` can never disagree. A check is skipped, with the reason, when its prerequisite is missing; it fails only when a service answers with the wrong content or refuses a call that was set up.

| IQ | Checks | What a pass proves |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> Work IQ | `WORK-1`, `WORK-2` | The gateway lists its tools for you, and it finds the seed emails. A reachable gateway with no seed email is a warning that names the missing mail, and used-up credits are a failure that names the fix |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> Web IQ | `WEB-1`, `WEB-2` | A web search and a news search each return results, and every result carries a URL, so an answer can cite it |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> Foundry IQ | `FOUNDRY-1` to `FOUNDRY-3` | The knowledge bases answer through MCP with sources |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> Fabric IQ | `FABRIC-LH-1` to `FABRIC-AGENT-3` | The lakehouse, the ontology and the data agent return the sample's numbers. This one takes up to three minutes |

![Live app, Verify view](./assets/evidence/live-app-verify.png)

<sub>Every area run from the page on 2026-12-22, in 162 seconds: Foundry IQ passed 3 of 3, Web IQ 2 of 2 and Fabric IQ 10 of 11, with the known gap as a warning. Work IQ passed `WORK-1` and failed `WORK-2` because its credits were used up, and the row shows the fix. The full command-line run earlier the same day passed both Work IQ checks.</sub>

## Safe to run on your machine

The server holds your sign-ins, so it is built like something that must not be tricked into using them.

| Protection | What it does |
|---|---|
| Loopback only | It refuses to start on any address except `127.0.0.1`, `localhost` or `::1` |
| Exclusive port | A second copy cannot share its port. On Windows, address reuse would let another process take over the first one's requests, so the port is bound exclusively |
| Host check | A request whose `Host` is not the server's own address is refused, which defeats DNS rebinding |
| Same-page requests only | A POST needs a custom header that a browser never adds to a cross-site request, and a matching `Origin` when one is sent |
| No secrets to the browser | The status endpoint returns booleans and names. No key, token or account record ever leaves the server |
| Strict page policy | A Content Security Policy allows only the app's own files, and the script never uses `innerHTML`, `eval` or inline styles |

> [!WARNING]
> Do not share your screen with the Work IQ lane open unless you mean to show your mail. The answer and its evidence are your real messages. For a public session, use a test user with only the three seed emails.

## Retarget the story

The page, the server and the lane code contain no example-domain words. To tell another story, copy `samples/live-app/scenario.json`, change it, and start the server with `--scenario`. `-Action App` does not pass that option, so start the server directly, with the Python of the sample's environment (use `.venv/bin/python` on Linux or macOS):

```powershell
.upstream/iqdeepdive/.venv/Scripts/python samples/live-app/server.py --env-file .upstream/iqdeepdive/.env --scenario my-scenario.json --open
```

| Step | Edit |
|---|---|
| **1** | `question`: the business question the page opens with |
| **2** | `defaults`: the sub-question each IQ is asked, and its `options` (the knowledge base, the Fabric mode and tool, the Web IQ route) |
| **3** | `prompts`: the library. Keep one preset with the id `story` that asks all four IQs |
| **4** | `guard.domainTerms`: your domain's words, so a test can prove none of them leaks into shared code |
| **5** | `scripts/live/expectations.json`: the facts the Verify checks expect from your data |

Every field is in [12 - Configuration reference](./12-configuration-reference.md#the-live-app), and a test retargets the app to a second domain with only this file changed.

## Cost

| What | Bills when | Notes |
|---|---|---|
| Fabric capacity | While it runs | `-Action Pause` stops it |
| Chat model | Per token | One short call to plan and one to answer per question |
| Work IQ | Per use, through Copilot credits | Microsoft documents a variable charge for the Chat and Context APIs and 0.1 credit per Tool API call; confirm in your own usage reports ([Work IQ general availability](https://www.microsoft.com/en-us/licensing/news/work-iq-general-availability)). When a limit or the prepaid balance runs out, the lane says **Blocked** until an administrator restores it ([13](./13-live-deployment.md#work-iq-credits)) |
| Web IQ | Per call | Web search is listed at $7 per 1,000 calls ([Web IQ pricing](https://learn.microsoft.com/en-us/web-iq/resources/pricing)); the default limit is 15 queries per second |

Check current prices before a long session. The app makes one call per IQ per question and nothing in the background.

---

Next: [05 - Troubleshooting](./05-troubleshooting.md#the-live-app) →

*Last updated: 2026-12-22*
