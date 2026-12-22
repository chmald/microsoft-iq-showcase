[README](../README.md) › [Documentation map](../README.md#documentation-map) › 12 Configuration reference

# 12 - Configuration reference: what you can change

<p>
<img src="./assets/icons/gear.svg" width="40" alt="Configuration"/>&nbsp;
<img src="./assets/icons/code.svg" width="40" alt="Scenario file"/>&nbsp;
<img src="./assets/icons/file.svg" width="40" alt="Click-through page"/>&nbsp;
<img src="./assets/icons/folder.svg" width="40" alt="Local identifiers"/>&nbsp;
<img src="./assets/icons/key-vault.svg" width="40" alt="Secrets stay out"/>&nbsp;
<img src="./assets/icons/toolbox.svg" width="40" alt="Tooling"/>
</p>

![Partly live-tested](./assets/badges/partly-live-tested.svg) ![Offline](./assets/badges/offline.svg) ![Docs and click-through](./assets/badges/docs-first.svg)

This page lists every value you can set in this pattern, so nobody has to read code to retarget the story, deploy the live sample data, record a live environment or regenerate the visuals. The offline click-through has one domain-specific file, the scenario, and provisions nothing. The optional live deployment is a single script that orchestrates Microsoft's pinned sample repositories; its settings live in one identifiers file and a few script parameters. A guard test fails if a key, option, setting or environment variable is missing from this page.

## At a glance

| | Where | What you change |
|---|---|---|
| <img src="./assets/icons/code.svg" width="24" alt=""/> | `samples/click-through/scenario.js` | The story: question, evidence, answer, links, steps. The only domain-specific file of the offline page |
| <img src="./assets/icons/folder.svg" width="24" alt=""/> | `demo-ids.local.json` | Your tenant and subscription, the live deployment options, and the identifiers the script writes back. Gitignored |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | `scripts/live/live-demo.ps1` | The live deployment and its extras: `Plan`, `Check`, `Deploy`, `Test`, `App`, `WorkIqSetup`, `SignIn`, `WebIqSetup`, `WebIqKey`, `Pause`, `Resume` and `Teardown` |
| <img src="./assets/icons/file.svg" width="24" alt=""/> | `scripts/live/upstream.lock.json` and `scripts/live/expectations.json` | The pinned sample revisions, and the facts the live smoke test expects from that data |
| <img src="./assets/icons/m365-search.svg" width="24" alt=""/> | `samples/live-app/scenario.json` | The story of the live app: the question, one prompt per IQ and the prompt library. The only domain-specific file of the live app |
| <img src="./assets/icons/toolbox.svg" width="24" alt=""/> | Script options and one environment variable | Diagram export, doc lint and badges |

## Where configuration lives

[![Configuration flow](./assets/configuration-flow.png)](./assets/configuration-flow.png)

<sub>Editable source: [`assets/configuration-flow.drawio`](./assets/configuration-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Configuration source | Feeds | Precedence |
|---|---|---|
| `scenario.js` | The click-through page and its presenter notes | None: each source feeds one consumer |
| `demo-ids.local.json` | `live-demo.ps1`, which also writes learned identifiers back into it | Script switches win over this file; this file wins over the defaults in the tables below |
| `upstream.lock.json` | `live-demo.ps1`: which Microsoft commits to deploy, quota to check, knowledge base names | The file is the only source |
| `expectations.json` | `smoke_test.py`: the questions it asks and the facts it expects back | The file is the only source; `--expectations` swaps in another file |
| `scenario.json` | The live app: its page text, prompt library and the options each IQ is called with | The file is the only source; `--scenario` swaps in another file |
| `.env` of the sample, then the process environment | `smoke_test.py` and the live app: endpoints, deployment names, the Work IQ app and the Web IQ key | The `.env` file wins; the process environment fills gaps |
| The sample's own settings (`azd env set`) | The Microsoft templates and scripts | Set after `live-demo.ps1` has applied its values, they win on the next `azd provision` |
| `DRAWIO_EXE` and script options | The tooling | Command-line options win over defaults |

## The scenario file

`samples/click-through/scenario.js` assigns one JSON object to `window.IQ_SCENARIO`. It must stay strict JSON so tests can parse it. The shared engine, styles and page contain no example-domain words.

| Key | Type | What it controls |
|---|---|---|
| `meta` | object | Page title, subtitle, company and persona names, the illustrative-data notice (key `syntheticNotice`) and the simulated-action notice |
| `guard` | object | `domainTerms`: lowercase words that belong only to the example domain and must never appear in shared code |
| `iqs` | array of 4 | The four IQs: `id`, `name`, `color`, `icon`, `asks`, `definition`, `provides`, `access` and `notes` |
| `question` | string | The business question the user asks |
| `plan` | array | One sub-question per IQ |
| `evidence` | object | Evidence cards for each lane; the Fabric lane also has a graph, a rule, facts and a gated action |
| `answer` | object | The summary, cited points and gated actions |
| `composition` | object | The two composition patterns and the status and identity notes on the "under the hood" step |
| `takeaways` | array | One takeaway per IQ |
| `links` | array | Public documentation links shown on the last step |
| `steps` | array | The ten steps: `id`, `title`, `view`, `caption` and presenter `notes` |

<details><summary><b>Evidence item shape and constraints</b></summary>

Every evidence item has `id`, `kind`, `icon`, `title`, `snippet`, `meta` and `cite`. Rules the tests enforce:

- Every `cite` in `answer` points at an existing evidence id.
- Every `icon` names a file in `docs/assets/icons`.
- Every lane has at least two evidence items.
- Fabric graph edges point at existing nodes.
- `links` are `https` URLs on `learn.microsoft.com` or `github.com`.
- Exactly four IQs with the ids `work`, `fabric`, `foundry` and `web`.

</details>

## Live deployment

`scripts/live/live-demo.ps1` is the single entry point for the live demo. It needs PowerShell 7, git, uv and the Azure Developer CLI (azd) with the `azure.ai.agents` and `azure.ai.connections` extensions. See [13 Live deployment](./13-live-deployment.md) for the walkthrough.

### Script parameters

| Parameter | Default | Effect |
|---|---|---|
| `-Action` | required | What to do. See the next table |
| `-IdsFile` | `demo-ids.local.json` in the repository root | The identifiers file to read, and to update with what the deployment learns |
| `-Only` | `all` | `Test` only: run `all` checks, or only the `foundry`, `fabric`, `work` or `web` checks |
| `-SkipFabric` | off | Ignore the Fabric option in the identifiers file and deploy without Fabric items |
| `-SkipIqSeries` | off | Do not seed the IQ Series sample or write its cookbook settings |
| `-RequireFabricIQ` | off | Treat the Fabric IQ items as required. `Deploy` stops before provisioning when Fabric refuses to create an ontology or a data agent, and `Test` fails, instead of skipping, every Fabric IQ check that could not run. It cannot be combined with `-SkipFabric`, a `fabric` option of `none`, or `-Only` set to `foundry`, `work` or `web` |
| `-RequireWorkIQ` | off | `Test` only: fail, instead of skipping, every Work IQ check that could not run, because the Work IQ app is not set up or nobody has signed in. It cannot be combined with `-Only` set to `foundry`, `fabric` or `web` |
| `-RequireWebIQ` | off | `Test` only: fail, instead of skipping, every Web IQ check that could not run because `WEB_IQ_KEY` is missing. It cannot be combined with `-Only` set to `foundry`, `fabric` or `work` |
| `-ProbeFabricIQ` | off | `Check` only: create and then delete a throwaway ontology and data agent in the Fabric workspace, to learn whether your tenant lets Fabric create them. It needs the workspace, so it reports "no workspace yet" until a `Deploy` has created one |
| `-DeviceCode` | off | `SignIn` only: sign in to Work IQ with a code you type at a Microsoft page instead of a browser window, for a machine without a browser |
| `-Port` | `8787` | `App` only: the local port of the live app. `0` picks a free port |
| `-NoBrowser` | off | `App` only: do not open the live app in the default browser |
| `-ShowIds` | off | Print full identifiers. By default every GUID is masked, which is safer on a shared screen |
| `-Force` | off | `Teardown` only: skip the typed confirmation |

| `-Action` | Changes anything? | What it does |
|---|---|---|
| `Plan` | No, and makes no network calls | Prints the resolved settings, the pinned sources and the steps |
| `Check` | No (with `-ProbeFabricIQ` it briefly creates and deletes two throwaway Fabric items) | Preflight: tools, identity, subscription, roles, providers, quota, Fabric, and Work IQ and Web IQ readiness |
| `Deploy` | Yes | Runs `Check`, fetches the pinned sources, makes sure the Fabric workspace exists and probes whether Fabric will create the IQ items there (an existing capacity only), provisions, seeds the IQ Series sample, writes settings, records outputs |
| `Test` | No | Runs the live smoke test against the deployed environment |
| `App` | No | Starts the live app on this machine and opens it in the browser. It stops when you press Ctrl+C |
| `WorkIqSetup` | Yes, in Microsoft Entra | Runs the sample's own `create-workiq-entra.py` to create or reuse the single-tenant Work IQ app, grant tenant-wide consent for `WorkIQAgent.Ask` and write `WORK_IQ_SEARCH_ENTRA_APP_ID` to the sample's `.env`. It needs the Global Administrator or Cloud Application Administrator role |
| `SignIn` | No | Signs you in to Work IQ once, in a browser or with `-DeviceCode`, and keeps the account record in `work-iq-signin.local.json` |
| `WebIqSetup` | Yes, in Azure | Registers the `Microsoft.WebIQ` provider and creates the Web IQ account `webiq` plus ten hex characters in the demo resource group, then prints the two portal steps that have no API |
| `WebIqKey` | Writes the sample's `.env` | Asks for a Web IQ API key (the `WEB_IQ_KEY` environment variable is used when set, and the input is hidden), checks it with one search and saves it only when Web IQ accepts it |
| `Pause` | Yes | Suspends the Fabric capacity so its hourly billing stops |
| `Resume` | Yes | Starts the Fabric capacity again |
| `Teardown` | Yes, destructive | Deletes the Fabric workspace the sample created, the Work IQ app that `WorkIqSetup` created, then every Azure resource (the Web IQ account included) with `azd down --purge` |

| Exit code | Meaning |
|---|---|
| `0` | The action completed |
| `1` | It stopped on an error, or `Check` found a `FAIL` row. With `-RequireFabricIQ`, `Deploy` also stops here, before provisioning, when Fabric refuses to create an ontology or a data agent |
| `2` | `Deploy` finished the Azure side, but a Fabric item is missing or a step of the sample's hook still failed after the last pass. The output says which, and what to change before you re-run |

### The `deployment` group

Keys of the `deployment` group in `demo-ids.local.json`. All are optional, and a blank value means the default.

| Key | Default | Effect |
|---|---|---|
| `environmentName` | `iq-showcase` | The azd environment name and the base of the resource names. 3 to 20 lowercase letters, digits and hyphens, starting with a letter |
| `location` | `swedencentral` | Region for Foundry, the model deployments and Azure AI Search. Pick one with quota; `Check` reads your quota |
| `resourceGroup` | `rg-<environmentName>` | The resource group the template creates |
| `searchSku` | `basic` | Azure AI Search SKU: `basic`, `standard`, `standard2`, `standard3`, `storage_optimized_l1` or `storage_optimized_l2`. Microsoft's template defaults to `standard` |
| `fabric` | `create` | `create` lets the template create an F2 capacity, `existing` reuses a capacity you already have, `none` deploys no Fabric items |
| `fabricCapacityName` | none | Required when `fabric` is `existing`: the capacity name |
| `fabricCapacityResourceGroup` | none | Required when `fabric` is `existing`: the capacity's resource group |
| `seedIqSeries` | `true` | Seed the NASA Earth at Night knowledge base from the IQ Series sample and write its cookbook settings |
| `python` | automatic | The Python request passed to uv. Automatic is `3.13`, or an x64 `3.13` on Windows on Arm, where some locked packages have no native wheel |

### Values the script writes back

After `Deploy`, the script records what it learned in the same file, so the next step does not need you to copy identifiers around.

| Key | Meaning |
|---|---|
| `projectEndpoint` | The Foundry project endpoint (`foundryIq` group) |
| `searchServiceName` | The Azure AI Search service name (`foundryIq` group) |
| `knowledgeBaseName` | The HR knowledge base, from `upstream.lock.json` (`foundryIq` group) |
| `iqSeriesKnowledgeBaseName` | The NASA knowledge base, when seeded (`foundryIq` group) |
| `capacityName` | The Fabric capacity in use (`fabricIq` group) |
| `workspaceId` | The Fabric workspace the sample created (`fabricIq` group) |
| `ontologyId` | The Fabric ontology item (`fabricIq` group) |
| `ontologyMcpUrl` | The ontology's MCP endpoint (`fabricIq` group) |

### azd settings the script applies

The script applies these to the azd environment inside the pinned `iqdeepdive` checkout before it provisions. You never set them by hand.

| Setting | Set when | Effect |
|---|---|---|
| `AZURE_TENANT_ID` | always | The tenant the template and the sample scripts authenticate to |
| `AZURE_SUBSCRIPTION_ID` | always | The target subscription |
| `AZURE_LOCATION` | always | The region, from `location` |
| `AZURE_RESOURCE_GROUP` | always | The resource group name. Microsoft's template requires it to be set |
| `AZURE_AI_SEARCH_SKU_NAME` | always | The Search SKU, from `searchSku` |
| `ENABLE_FABRIC_CAPACITY` | always | `true` only when `fabric` is `create` |
| `ENABLE_FABRIC_ITEMS` | always | `true` unless `fabric` is `none`: creates the lakehouse, ontology, graph, semantic model, report and data agent |
| `FABRIC_TENANT_ID` | Fabric on | The tenant for Fabric authentication. When the template does not create the capacity it writes an empty value back, so in `existing` mode the script also writes it into the sample's `.env` |
| `FABRIC_ADMIN_UPN` | `fabric` is `create` | The signed-in user, added as administrator of the new capacity |
| `FABRIC_WORKSPACE_ID` | `fabric` is `existing` | The workspace the script creates, or reuses, on your capacity. Microsoft's sample supports a workspace you already manage this way, and the template cannot overwrite it |

> [!NOTE]
> Microsoft's samples have more switches, for example `ENABLE_WORK_IQ`, `ENABLE_WORK_IQ_KB_TOOLBOX`, `FABRIC_PORTAL_BASE_URL` and `AZURE_AI_PROJECT_DEPLOYMENTS`. This script leaves them alone. Set them with `azd env set` in `.upstream/iqdeepdive` and re-run `-Action Deploy`; they are described in the upstream README.

### Environment variables the script sets for child processes

The script sets these for the tools it starts, and removes the seeder values when the seeder finishes. To choose the interpreter, set the `python` key: the script overwrites any `UV_PYTHON` already in your session.

| Variable | Set for | Meaning |
|---|---|---|
| `UV_PYTHON` | uv and azd hooks | The Python request from `python`, so the locked environment and the sample hooks use the same interpreter |
| `PYTHONUTF8` | azd hooks, the smoke test and the live app | Forces UTF-8 output, so the samples' symbols print on every Windows code page |
| `AZD_SKIP_UPDATE_CHECK` | azd | Silences the azd update notice |
| `AZURE_CONFIG_DIR` | `WorkIqSetup` | An empty temporary Azure CLI profile, so the sample's Work IQ script, which tries the Azure CLI before azd, never picks up an ambient az login that may belong to another tenant. The script removes the folder and the variable afterwards |
| `SEARCH_ENDPOINT` | the IQ Series seeder | The Azure AI Search endpoint |
| `AOAI_ENDPOINT` | the IQ Series seeder | The Azure OpenAI endpoint of the Foundry account |
| `EMBEDDING_MODEL` | the IQ Series seeder | `text-embedding-3-large` |
| `EMBEDDING_DEPLOYMENT` | the IQ Series seeder | The embedding deployment name |
| `GPT_MODEL` | the IQ Series seeder | The chat model name |
| `GPT_DEPLOYMENT` | the IQ Series seeder | The chat deployment name |
| `AZURE_TENANT_ID` | the IQ Series seeder | The target tenant, so the seeder signs in to the right directory |
| `AZURE_TOKEN_CREDENTIALS` | the IQ Series seeder | `AzureDeveloperCliCredential`: the seeder may only use azd, never the ambient az login |

### Smoke test options and settings

`scripts/live/smoke_test.py` runs inside the sample's Python environment. `live-demo.ps1 -Action Test` passes the first four options; run it yourself for anything else. It shares its settings and sign-in helpers with the live app through `iq_common.py`, and the Work IQ and Web IQ calls through `iq_lanes.py`.

| Option | Default | Effect |
|---|---|---|
| `--env-file` | required | The `.env` file the sample generated during provisioning |
| `--expectations` | `expectations.json` next to the script | The questions and the facts to expect |
| `--only` | `all` | Limit the run to `foundry`, `fabric`, `work` or `web` |
| `--timeout` | `120` | Seconds to wait for each answer. Fabric answers take 30 to 60 |
| `--table-wait` | `180` | Seconds to keep listing the lakehouse tables until every expected one appears. For a while after a Fabric capacity resumes, Fabric lists only some of them. `0` lists once |
| `--kb-api-version` | `2026-05-01-preview` ![Preview](./assets/badges/preview.svg) | The Search REST api-version for the knowledge base MCP endpoint. The default is the version the pinned sample's notebooks use. Microsoft Learn's current guidance names newer versions, so pass one if this one has been retired |
| `--json-out` | none | Write the results to this JSON file |
| `--require-fabric-iq` | off | Fail, instead of skip, every Fabric IQ check that could not run: no ontology or data agent was created, or the capacity is paused. A check with a `knownGap` stays a warning. `live-demo.ps1 -RequireFabricIQ` passes it |
| `--require-work-iq` | off | Fail, instead of skip, every Work IQ check that could not run: the Work IQ app is not set up, or nobody has signed in. `live-demo.ps1 -RequireWorkIQ` passes it |
| `--require-web-iq` | off | Fail, instead of skip, every Web IQ check that could not run because `WEB_IQ_KEY` is missing. `live-demo.ps1 -RequireWebIQ` passes it |

The smoke test and the live app read these settings from that `.env` file, then from the process environment.

| Setting | Meaning |
|---|---|
| `AZURE_TENANT_ID` | The tenant they sign in to through azd |
| `AZURE_AI_SEARCH_SERVICE_ENDPOINT` | The Azure AI Search endpoint that hosts the knowledge bases |
| `AZURE_AI_SEARCH_KNOWLEDGE_BASE_NAME` | The knowledge base the live app asks when a prompt names none |
| `FABRIC_ONTOLOGY_MCP_URL` | The ontology's MCP endpoint. Without it the ontology checks are skipped |
| `FABRIC_DATA_AGENT_MCP_URL` | The data agent's MCP endpoint. Without it the data agent checks are skipped |
| `FABRIC_WORKSPACE_ID` | The Fabric workspace the sample created. Without it the lakehouse data checks are skipped |
| `AZURE_OPENAI_ENDPOINT` | The Azure OpenAI endpoint of the Foundry account. The live app calls the project's chat deployment here to plan and to write the answer |
| `AZURE_OPENAI_CHATGPT_DEPLOYMENT` | The chat deployment the live app calls |
| `AZURE_OPENAI_CHATGPT_MODEL_NAME` | The model name the live app shows in its header |
| `WORK_IQ_SEARCH_ENTRA_APP_ID` | The Work IQ app that `WorkIqSetup` created (the sample's own setting name). Work IQ checks and the app's Work IQ lane need it, together with a saved sign-in |
| `WORK_IQ_SEARCH_ENTRA_TENANT_ID` | The tenant of that app. Falls back to `AZURE_TENANT_ID` |
| `WEB_IQ_KEY` | Your Web IQ API key. The Web IQ checks and the app's Web IQ lane send it in the `x-apikey` header, and it is never printed, logged or returned to the browser. It is a secret: `WebIqKey` saves it in the sample's gitignored `.env` |
| `WEBIQ_BASE_URL` | Optional. Where the Web IQ REST API lives, `https://api.microsoft.ai/v3` by default, the name the IQ Series cookbook uses |

A check is skipped, and its row says why, when a setting it needs is missing, the Fabric capacity is paused, or nobody has signed in to Work IQ.

### The live app

`samples/live-app/server.py` is a small local web server. `live-demo.ps1 -Action App` starts it inside the sample's Python environment; run it yourself with the sample's interpreter for anything else. [14 - The live app](./14-live-app.md) explains what it does.

| Option | Default | Effect |
|---|---|---|
| `--env-file` | required | The `.env` file the sample generated during provisioning |
| `--port` | `8787` | The local port. `0` picks a free one. A port that is already in use is an error, never shared |
| `--host` | `127.0.0.1` | The local address. Only `127.0.0.1`, `localhost` and `::1` are accepted, because the server holds your sign-ins |
| `--scenario` | `scenario.json` next to the server | The story: the question, the prompt per IQ and the prompt library |
| `--open` | off | Open the page in the default browser |

`scripts/live/workiq_auth.py` signs you in to Work IQ from a terminal. `live-demo.ps1 -Action SignIn` runs it.

| Option | Default | Effect |
|---|---|---|
| `--env-file` | required | The `.env` file the sample generated during provisioning |
| `--device-code` | off | Sign in with a code you type at a Microsoft page, not a browser window |
| `--status` | off | Report whether the saved sign-in still works, and change nothing |

The sign-in is an account record (a username and a tenant, no secret) in `work-iq-signin.local.json` in the repository root, which Git ignores. The refresh token itself lives in the operating system's encrypted token cache under the name `microsoft-iq-showcase-work-iq`.

#### `scenario.json`

The only domain-specific file of the live app. The page, the server and the lane code contain no example-domain words, and a test retargets the app to a second domain by changing this file alone.

| Field | Meaning |
|---|---|
| `meta` | The page text: `title`, `subtitle` and `liveNotice`, the badge that says every answer is live |
| `guard` | `domainTerms`: lowercase words of the example domain. A test fails if any of them appears in the shared files |
| `question` | The business question the page opens with |
| `defaults` | One entry per IQ (`work`, `fabric`, `foundry`, `web`), used when a question is typed rather than chosen from the library |
| `prompt` | Inside `defaults` and inside a prompt's `lanes`: the sub-question that IQ is asked |
| `options` | Inside `defaults` and inside a prompt's `lanes`: how that IQ is called. A prompt's options are merged over the defaults |
| `knowledgeBase` | Foundry IQ option: the knowledge base to ask |
| `mode` | Fabric IQ option: `ontology` (the default) asks the ontology, `agent` asks the data agent |
| `tool` | Fabric IQ option: the ontology tool to call, `ask_ontology` by default |
| `argument` | Fabric IQ option: the name of the tool's question argument, `request` by default |
| `path` | Web IQ option: `/search/news` or `/search/web` |
| `maxResults` | Web IQ option: how many results to ask for |
| `prompts` | The prompt library: a list of presets, shown in the left column |
| `id` | Inside a prompt: its identifier. The server looks a prompt's options up by it. `story` is required |
| `group` | Inside a prompt: the heading it is listed under |
| `title` | Inside a prompt: the card's title |
| `note` | Inside a prompt: one line under the title |
| `lanes` | Inside a prompt: the IQs it asks, each with its own `prompt` and optional `options`. A preset that lists one IQ asks only that one |

### Data files

| File | Key | Meaning |
|---|---|---|
| `upstream.lock.json` | `sources` | The two Microsoft repositories with `url`, the pinned `commit`, `license` and what each `provides` |
| `upstream.lock.json` | `models` | The chat and embedding deployments the template needs: `usageName`, `capacity` and a `note`. `Check` compares them with your quota |
| `upstream.lock.json` | `knowledgeBases` | The knowledge base names: `hr` for the Deep Dive sample and `nasa` for the IQ Series sample |
| `upstream.lock.json` | `fabric` | The `workspaceName` the sample creates by default (the script creates a workspace with this name on a capacity you already have, and `Teardown` deletes only a workspace with this name), and the `requiredSettings` the script verifies in the sample's `.env` after provisioning, because the sample's hook carries on after a failed step |
| `upstream.lock.json` | `workIq` | The public Work IQ application ID used by the read-only readiness probe |
| `upstream.lock.json` | `dataset` | The retail dataset's `repository` and `commit`, for reference |
| `expectations.json` | `foundryIq` | Checks against the knowledge bases |
| `expectations.json` | `fabricData` | Checks against the lakehouse tables and rows, read through the Fabric and OneLake REST APIs. These need no ontology |
| `expectations.json` | `fabricIq` | Checks against the ontology ![Preview](./assets/badges/preview.svg), which needs the ontology feature to be enabled in the tenant |
| `expectations.json` | `fabricAgent` | Questions for the Fabric data agent ![Preview](./assets/badges/preview.svg), which is built over the ontology |
| `expectations.json` | `workIq` | Checks against Work IQ: the tools its gateway lists, and the answer about the seed emails. They run as the signed-in user |
| `expectations.json` | `webIq` | Checks against Web IQ: a web search and a news search, each of which must return results that carry a URL |
| `iq_common.py` | none | Settings, azd tokens, MCP sessions and answer judging, shared by the smoke test and the live app |
| `iq_lanes.py` | none | The four IQ calls, the plan and the grounded answer, shared by the smoke test and the live app |
| `workiq_auth.py` | none | The Work IQ sign-in and its saved account |
| `scenario.json` | none | The live app's story, described above |
| `server.py` | none | The live app's local server, described above |
| `work-iq-signin.local.json` | none | The Work IQ account record that `SignIn` writes. Gitignored |

Every check in `expectations.json` has these fields.

| Field | Meaning |
|---|---|
| `id` | A unique label such as `FABRIC-2` |
| `name` | What the check proves, in words |
| `type` | `tools` lists a knowledge base's tools (or, for `workIq`, the Work IQ gateway's tools), `retrieve` queries a knowledge base, `tool` calls an ontology tool, `agent` asks the data agent a question, `ask` asks Work IQ a question, `tables` lists a lakehouse's Delta tables, `rows` joins and compares lakehouse rows. `webIq` checks have no `type` |
| `knowledgeBase` | The knowledge base to ask, for `tools` and `retrieve` |
| `queries` | The questions for `retrieve` |
| `question` | The question for `agent` (sent as the data agent tool's `userQuestion` argument) and for `ask` (sent to Work IQ's `ask` tool) |
| `knownGap` | For `agent`: a note about a limitation you know about. A wrong answer then becomes a warning that carries the note, instead of a failure. A right answer still passes, so a gap that closes needs no edit, and an error still fails |
| `needsSeed` | For `ask`: what to tell the reader when Work IQ answers but the answer lacks the expected words, because the seed emails are missing or not indexed yet. The result is then a warning that carries this note, not a failure |
| `path` | For `webIq`: the Web IQ route, `/search/web` or `/search/news` |
| `query` | For `webIq`: the search query |
| `minResults` | For `webIq`: how many results must come back. Every result must carry a URL, so an answer can cite it |
| `tool` | The tool name for `tool` |
| `arguments` | The tool arguments for `tool`, for example the natural-language `request` |
| `lakehouse` | The lakehouse to read, for `tables` and `rows` |
| `file` | The CSV file the sample uploaded to the lakehouse, for `rows`. Inside `join` it names the second file |
| `where` | Column and value pairs a `rows` check keeps, for example the product SKU |
| `join` | How a `rows` check names its rows: the second `file`, the column to join `on`, the `label` column, and optionally the `value` column to read from that second file |
| `on` | Inside `join`: the column the two files share |
| `label` | Inside `join`: the column that names each result, for example a city |
| `value` | The column to compare, for `rows`. Inside `join` it overrides that column with one from the second file |
| `expectRows` | For `rows`: each label must have exactly this value |
| `expectAbsent` | For `rows`: these labels must have no row at all |
| `expectAll` | Every one of these strings must appear in the answer. For `tables`, each one must be listed as a table name, exactly and ignoring case |
| `expectAny` | At least one of these strings must appear |
| `expectRegex` | At least one of these patterns must match |

## Live-environment identifiers

Copy `demo-ids.template.json` to `demo-ids.local.json` and fill in `tenant`; everything else is optional. Keys that start with an underscore are notes. The offline page and the docs never read this file. Keep it out of slides, chat and Git.

| Group | Key | Meaning |
|---|---|---|
| `tenant` | `tenantId` | The tenant you will sign in to. Required for the live deployment |
| `tenant` | `subscriptionId` | The Azure subscription for Foundry IQ and Fabric IQ. Required for the live deployment |
| `deployment` | the keys above | Options for `live-demo.ps1` |
| `workIq` | `surface` | Which surface you will show: Microsoft 365 Copilot, Copilot Studio, Foundry or the CLI |
| `workIq` | `agentName` | The agent that has Work IQ |
| `workIq` | `notes` | Free text, for example the status line you quoted |
| `fabricIq` | `workspaceName` | The Fabric workspace |
| `fabricIq` | `capacityName` | The paid capacity |
| `fabricIq` | `ontologyName` | The ontology item |
| `fabricIq` | `dataAgentName` | The published data agent |
| `fabricIq` | `semanticModelName` | The Power BI semantic model |
| `foundryIq` | `projectEndpoint` | The Microsoft Foundry project endpoint |
| `foundryIq` | `searchServiceName` | The Azure AI Search service |
| `foundryIq` | `knowledgeBaseName` | The knowledge base |
| `foundryIq` | `agentName` | The agent connected to the knowledge base |
| `webIq` | `resourceName` | The Web IQ Azure resource |
| `webIq` | `appId` | The Web IQ AppID |
| `webIq` | `scopeName` | An optional scope collection |
| `scenario` | `file` | Path to the scenario file |
| `scenario` | `domain` | A label for the domain the scenario describes |

> [!IMPORTANT]
> The identifiers file holds your tenant and subscription IDs. `.gitignore` excludes `demo-ids.local.json`, `*.local.*` and the `.upstream/` folder (which also holds the sample's generated `.env` files). Check `git status` before you commit.

## Script options

| Script | Option | Default | Effect |
|---|---|---|---|
| `scripts/export_diagrams.py` | `--scale` | `2.0` | Export scale; 2 is crisp on high-DPI screens and slides |
| `scripts/export_diagrams.py` | `--border` | `20` | Border around the exported diagram, in pixels |
| `scripts/export_diagrams.py` | `--check` | off | Export nothing; exit 1 if any PNG is missing or older than its `.drawio` |
| `scripts/lint_doc_visuals.py` | `--root` | current folder | Repository root to lint |
| `scripts/lint_doc_visuals.py` | `--strict` | off | Treat warnings as errors |
| `scripts/lint_doc_visuals.py` | `--no-diagram` | none | Comma-separated doc file names exempt from the diagram rule |
| `scripts/lint_doc_visuals.py` | `--quiet` | off | Print only the summary and errors |
| `scripts/make_badges.py` | `--version` | none | Also write `version.svg` |
| `scripts/make_badges.py` | `--badge` | none | Add a badge as `NAME:LABEL:VALUE:COLOR`; repeatable |
| `scripts/make_badges.py` | `--no-standard` | off | Write only the `--badge` and `--version` badges |

## Environment variables

> [!NOTE]
> You never need to export a variable. The only one you can set yourself is the optional `DRAWIO_EXE`. The live scripts take their values from the identifiers file and their parameters; the variables they set for child processes are listed above, and the settings the smoke test reads are in its own table.

| Variable | Read by | Meaning |
|---|---|---|
| `DRAWIO_EXE` | `scripts/export_diagrams.py` | Full path to the draw.io desktop program. When it is set and the file exists, it is used before the `PATH` and the standard install locations |

## Recipes

| Goal | What to do |
|---|---|
| Retarget the story to another domain | Edit `scenario.js`: `meta`, `question`, `plan`, `evidence`, `answer`, `takeaways`, `steps`; list the new domain's words in `guard.domainTerms`; run `uv run --with pytest pytest -q`; step through the page |
| Add or reword an IQ explanation | Edit the matching entry in `iqs` (`definition`, `asks`, `notes`); keep Microsoft's definitions verbatim where they are quoted |
| Change a status or add a source on the "under the hood" step | Edit `composition` and keep the status markers honest |
| Present from a deep link | Append `#step=3` to the page address |
| Edit a diagram | Open the `.drawio` in draw.io, save, then `python scripts/export_diagrams.py docs/assets` and look at the PNG |
| Regenerate the badges | `python scripts/make_badges.py docs/assets/badges --no-standard --version 1.0.0 --badge "work-iq:Microsoft IQ:Work IQ:#0078D4"`, then add one `--badge NAME:LABEL:VALUE:#RRGGBB` entry for each other file in `docs/assets/badges` |
| Use a custom draw.io install | Set `DRAWIO_EXE` to its full path before exporting |
| See what a deployment would do | `./scripts/live/live-demo.ps1 -Action Plan` (no network calls) |
| Check that your tenant is ready | `./scripts/live/live-demo.ps1 -Action Check` (read-only) |
| Deploy the sample data | Fill in `tenant`, then `./scripts/live/live-demo.ps1 -Action Deploy` |
| Deploy to another region | Set `location` and a new `environmentName` (an azd environment cannot change region), run `-Action Check` to confirm quota, then `-Action Deploy` |
| Reuse a Fabric capacity you already have | Set `fabric` to `existing` plus `fabricCapacityName` and `fabricCapacityResourceGroup` |
| Deploy without Fabric | Set `fabric` to `none`, or pass `-SkipFabric` |
| Stop Fabric billing between demos | `-Action Pause`, and `-Action Resume` before the next one |
| Use a larger Search tier | Set `searchSku`, for example `standard`, and re-run `-Action Deploy` |
| Move to newer sample revisions | Change a `commit` in `upstream.lock.json`, re-run `-Action Deploy`, then `-Action Test`, and update `expectations.json` if the data changed |
| Point the live test at different data | Edit the questions and expected facts in `expectations.json` |
| Set up Work IQ | `-Action WorkIqSetup`, then a spending policy in the Microsoft 365 admin center, `-Action SignIn` and the three seed emails: steps 2 to 5 of [14](./14-live-app.md#set-up-and-run-it-step-by-step) |
| Set up Web IQ | `-Action WebIqSetup`, a key from the Web IQ Developer Portal, then `-Action WebIqKey`: steps 6 to 8 of [14](./14-live-app.md#set-up-and-run-it-step-by-step) |
| Replace the Web IQ key | Create a new key in the Web IQ Developer Portal and run `-Action WebIqKey` again; it checks the key before it replaces `WEB_IQ_KEY` |
| Check only one IQ, or require Work IQ and Web IQ | `-Action Test -Only work` (or `web`, `foundry`, `fabric`); `-Action Test -RequireWorkIQ -RequireWebIQ` fails when either did not really answer |
| Rehearse without spending Work IQ credits | `-Action Test -Only foundry` (or `fabric`, `web`), and untick the Work IQ lane in the live app |
| Work IQ says its AI credit quota is used up | A billing administrator restores the credits (raise the limits, add prepaid capacity or enable pay-as-you-go billing), then `-Action Test -Only work`: see [13](./13-live-deployment.md#work-iq-credits) |
| Run the live app on another port | `-Action App -Port 8788`; `-Port 0` picks a free one, and `-NoBrowser` keeps the browser closed |
| Retarget the live app | Copy `samples/live-app/scenario.json`, edit it, and start the server with `--scenario <file>`; see [14](./14-live-app.md#retarget-the-story) |
| Make the live app forget the Work IQ sign-in | Delete `work-iq-signin.local.json`; the Work IQ lane then says **Sign in needed** |
| Remove everything | `./scripts/live/live-demo.ps1 -Action Teardown`; it cannot remove the Work IQ spending policy or the Web IQ key |

> [!IMPORTANT]
> Secrets are never configuration. Sign in with your own identity, keep API keys such as `WEB_IQ_KEY` in the sample's gitignored `.env` or a secret store, and never commit a populated identifiers file. `.gitignore` already excludes `demo-ids.local.json`, `*.local.*` and `.upstream/`.

---

Next: [README](../README.md) →

*Last updated: 2026-12-22*
