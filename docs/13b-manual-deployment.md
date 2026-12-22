[README](../README.md) › [Documentation map](../README.md#documentation-map) › 13b Manual deployment

# 13b - Manual deployment: the same environment without the script

<p>
<img src="./assets/icons/gear.svg" width="40" alt="Manual steps"/>&nbsp;
<img src="./assets/icons/dev-console.svg" width="40" alt="Command line"/>&nbsp;
<img src="./assets/icons/entra-id.svg" width="40" alt="Microsoft Entra ID"/>&nbsp;
<img src="./assets/icons/foundry-project.svg" width="40" alt="Foundry project"/>&nbsp;
<img src="./assets/icons/ai-search.svg" width="40" alt="Azure AI Search"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Microsoft Fabric"/>&nbsp;
<img src="./assets/icons/subscription.svg" width="40" alt="Azure subscription"/>
</p>

![Manual path](./assets/badges/manual-path.svg) ![Microsoft sample data](./assets/badges/sample-data.svg) ![Optional](./assets/badges/optional.svg)

Some teams cannot run a PowerShell script against a tenant, and some workshops want every resource created in view of the audience. This page produces the same environment as `live-demo.ps1` with plain commands and the Azure and Fabric portals: the same two Microsoft sample repositories at the same pinned commits, one Foundry project, one Azure AI Search service with two knowledge bases and one Fabric workspace. It gives up the preflight, the tenant guard, the automatic retries and the smoke test, and it tells you where to do those by hand. Allow about twenty to thirty minutes more than the script, mostly typing and clicking; the waiting is the same.

## At a glance

| | Path | Use it when | What you do |
|---|---|---|---|
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | **A: plain commands** | You can run git, uv and azd, but want to see every step | Run the commands below |
| <img src="./assets/icons/storage.svg" width="24" alt=""/> | **B: portal only** | You cannot install tools, or want one small segment | Follow Microsoft's portal quickstarts ([below](#path-b-portal-only-quickstarts)); the data is smaller than the full sample |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | The script | You want one command, a tenant guard and a smoke test | [13 - Live deployment](./13-live-deployment.md) |

## What the script automates

[![One command, eight steps](./assets/live-deployment-flow.png)](./assets/live-deployment-flow.png)

<sub>Editable source: [`assets/live-deployment-flow.drawio`](./assets/live-deployment-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Script step | By hand | Portal equivalent |
|---|---|---|
| 1 Preflight | Check your roles, quota and capacity yourself, using the commands in [Before you start](#before-you-start) | Azure portal: subscription, Access control (IAM); Quotas; Microsoft Fabric capacities |
| 2 Fetch | `git fetch` each repository at its pinned commit | None |
| 3 Prepare Python | `uv sync` in the Deep Dive checkout | None |
| 4 Fabric capacity | Resume the capacity, create the workspace, record its ID | Azure portal: Microsoft Fabric capacities, then Resume. Fabric portal: Workspaces, New workspace |
| 5 azd environment | `azd env new` and `azd env set` | None |
| 6 Provision | `azd provision`, then repeat it if any Fabric identifier is missing | Azure portal: Resource groups, Deployments, to watch it |
| 7 Seed | Run the IQ Series seeder with six environment variables | Azure portal: AI Search, the `earth-at-night` index |
| 8 Record | Copy the endpoints into your own notes or `demo-ids.local.json` by hand | None |

> [!NOTE]
> Anything the script writes for you, such as `demo-ids.local.json`, the cookbook `.env` files and the Fabric identifiers it passes to the sample, you must populate by hand in this path.

## Phase 0: authenticate to the right tenant

Two tools are involved and each keeps its own sign-in, so sign in to both for the same tenant, then check both.

```powershell
az login --tenant <TENANT_ID>
az account set --subscription <SUBSCRIPTION_ID>
az account show --query "{tenant:tenantId, subscription:id, user:user.name}" -o table

azd auth login --tenant-id <TENANT_ID>
```

- [ ] `az account show` prints the tenant and subscription you intend.
- [ ] azd is signed in with the account you expect. The Microsoft scripts authenticate through azd, so this is the account that creates the resources.

> [!IMPORTANT]
> Never run a bare `az login` or `azd up` and assume the active account is right. The Azure CLI keeps one ambient account that changes whenever you sign in elsewhere. If azd was told to borrow the Azure CLI's account (`azd config set auth.useAzCliAuth true`), the two are the same account.

## Before you start

Check these by hand; the script's `Check` does it for you. Replace the placeholders.

| | Check | Command |
|---|---|---|
| <img src="./assets/icons/subscription.svg" width="24" alt=""/> | You are Owner (or Contributor plus User Access Administrator) | `az role assignment list --assignee <YOUR_UPN> --scope /subscriptions/<SUBSCRIPTION_ID> --include-inherited -o table` |
| <img src="./assets/icons/foundry-models.svg" width="24" alt=""/> | Model quota in the region | `az cognitiveservices usage list --location swedencentral --subscription <SUBSCRIPTION_ID> -o table`, then look for `OpenAI.GlobalStandard.gpt-5.4` (50 needed) and `OpenAI.GlobalStandard.text-embedding-3-large` (30 needed) |
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | A Fabric capacity you can use | Azure portal, Microsoft Fabric capacities. Note its name, resource group and state |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | azd extensions | `azd extension list --installed`, and `azd extension install azure.ai.agents azure.ai.connections` if either is missing |

## Path A: plain commands

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/code.svg" width="28" alt=""/> | Fetch both repositories at the pinned commits. | ☐ `git rev-parse HEAD` in each folder prints the commit below |
| **2** | <img src="./assets/icons/gear.svg" width="28" alt=""/> | Install the Deep Dive Python environment. | ☐ `uv sync` finishes without errors |
| **3** | <img src="./assets/icons/fabric.svg" width="28" alt=""/> | Fabric only: make sure the capacity is running and create a workspace on it. | ☐ You have a workspace ID |
| **4** | <img src="./assets/icons/folder.svg" width="28" alt=""/> | Create and configure the azd environment. | ☐ `azd env get-values` shows your values |
| **5** | <img src="./assets/icons/storage.svg" width="28" alt=""/> | Run the what-if, then provision. Repeat provisioning until the Fabric identifiers exist. | ☐ The Fabric identifiers are in `.env` |
| **6** | <img src="./assets/icons/ai-search.svg" width="28" alt=""/> | Seed the IQ Series sample into the same Search service. | ☐ "Seeding complete: 194 documents" |
| **7** | <img src="./assets/icons/file.svg" width="28" alt=""/> | Write the cookbook settings. | ☐ Each Foundry IQ episode has a `.env` |
| **8** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | Verify. | ☐ The smoke test passes, or the notebooks answer |
| **9** | <img src="./assets/icons/m365-people.svg" width="28" alt=""/> | Optional: set up Work IQ and Web IQ for the live app. | ☐ `smoke_test.py --only work` and `--only web` pass |

### Step 1: fetch the pinned sources

The commits are in [`scripts/live/upstream.lock.json`](../scripts/live/upstream.lock.json). Fetching by commit works with a shallow clone.

```powershell
$pins = [ordered]@{
  'iqdeepdive' = 'e38be1662259e5c564cfb202a91a44999c35f7df'
  'iq-series'  = 'af68eb05b03e9684e944fb19e7a76caea99ea869'
}
foreach ($name in $pins.Keys) {
  git init ".upstream/$name"
  git -C ".upstream/$name" remote add origin "https://github.com/microsoft/$name.git"
  git -C ".upstream/$name" fetch --depth 1 origin $pins[$name]
  git -C ".upstream/$name" -c advice.detachedHead=false checkout FETCH_HEAD
}
```

### Step 2: install the Python environment

```powershell
cd .upstream/iqdeepdive
uv sync --locked
```

<details><summary><b>If <code>uv sync --locked</code> fails</b></summary>

- **"The index ... is no longer configured"**: your uv uses a package index other than `pypi.org`. Run `uv sync` without `--locked`. It re-locks against your index and keeps the same versions.
- **A package fails to build on Windows on Arm** (for example `cryptography`): ask uv for an x64 Python, which runs under emulation: `$env:UV_PYTHON = 'cpython-3.13-windows-x86_64-none'`, delete `.venv`, and run `uv sync` again. Keep `UV_PYTHON` set for the rest of the steps so every uv command uses the same interpreter.

</details>

### Step 3: the Fabric capacity and workspace

Skip this step if you let the template create a capacity (option 1 in step 4); the sample then creates the workspace itself.

| Action | Command | Portal |
|---|---|---|
| Resume a paused capacity | `az rest --method post --url "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<CAPACITY_RG>/providers/Microsoft.Fabric/capacities/<CAPACITY_NAME>/resume?api-version=2023-11-01"` | Azure portal, Microsoft Fabric capacities, your capacity, Resume |
| Create the workspace | None, use the portal | [Fabric portal](https://app.fabric.microsoft.com): Workspaces, New workspace, name it `ContosoDIYWorkspace`, Advanced, License mode **Fabric capacity**, pick your capacity |
| Find the workspace ID | None | The GUID in the workspace's address, after `/groups/` |

### Step 4: the azd environment

```powershell
cd .upstream/iqdeepdive      # skip if you are already there

azd env new iq-showcase --subscription <SUBSCRIPTION_ID> --location swedencentral
azd env set -e iq-showcase AZURE_TENANT_ID <TENANT_ID>
azd env set -e iq-showcase AZURE_SUBSCRIPTION_ID <SUBSCRIPTION_ID>
azd env set -e iq-showcase AZURE_RESOURCE_GROUP rg-iq-showcase
azd env set -e iq-showcase AZURE_AI_SEARCH_SKU_NAME basic
azd env set -e iq-showcase ENABLE_FABRIC_ITEMS true
```

Then choose one Fabric option:

```powershell
# Option 1: the template creates an F2 capacity (it bills from creation)
azd env set -e iq-showcase ENABLE_FABRIC_CAPACITY true
azd env set -e iq-showcase FABRIC_ADMIN_UPN <YOUR_UPN>

# Option 2: a capacity you already have, with the workspace from step 3
azd env set -e iq-showcase ENABLE_FABRIC_CAPACITY false
azd env set -e iq-showcase FABRIC_WORKSPACE_ID <WORKSPACE_ID>
Add-Content .env "FABRIC_TENANT_ID=<TENANT_ID>"
Add-Content .env "FABRIC_WORKSPACE_ID=<WORKSPACE_ID>"
```

> [!WARNING]
> Option 2 needs the two `.env` lines. After provisioning, Microsoft's template writes an empty `FABRIC_CAPACITY_ID` and `FABRIC_TENANT_ID` back into the azd environment when it does not create a capacity, and the Fabric scripts need a tenant. Create `.env` first if it does not exist yet; the sample's scripts add to it.

### Step 5: preview and provision

```powershell
$env:PYTHONUTF8 = '1'
azd provision -e iq-showcase --preview     # what-if, changes nothing
azd provision -e iq-showcase               # about fifteen minutes; Azure AI Search alone takes around ten
```

The Deep Dive post-provision hook creates the Search indexes and knowledge bases, then the Fabric items. **Do not trust the exit code.** The hook carries on after a failed step, and one Fabric step can fail right after it creates its item. Check that these identifiers are in `.env`:

`FABRIC_WORKSPACE_ID`, `FABRIC_ONTOLOGY_ID`, `FABRIC_ONTOLOGY_MCP_URL`, `FABRIC_GRAPH_ID`, `FABRIC_WEB_ANALYTICS_LAKEHOUSE_ID`, `FABRIC_WEB_ANALYTICS_SEMANTIC_MODEL_ID`, `FABRIC_WEB_ANALYTICS_REPORT_ID`, `FABRIC_DATA_AGENT_ID` and `FABRIC_DATA_AGENT_MCP_URL`.

If any is missing, run `azd provision -e iq-showcase` again. Every step is idempotent and the next pass continues from the item that exists. Up to four passes may be needed; then read the traceback and see [05](./05-troubleshooting.md#live-deployment).

### Step 6: seed the IQ Series sample

The IQ Series sample has its own deployment, which would create a second Foundry project and Search service. Seeding its data into the service you already have is cheaper and gives you one environment. Read the values from `azd env get-values -e iq-showcase`.

```powershell
cd ../iq-series
$env:SEARCH_ENDPOINT        = '<AZURE_AI_SEARCH_SERVICE_ENDPOINT>'
$env:AOAI_ENDPOINT          = '<AZURE_OPENAI_ENDPOINT>'
$env:EMBEDDING_MODEL        = 'text-embedding-3-large'
$env:EMBEDDING_DEPLOYMENT   = '<AZURE_OPENAI_EMBEDDING_DEPLOYMENT>'
$env:GPT_MODEL              = '<AZURE_OPENAI_CHATGPT_MODEL_NAME>'
$env:GPT_DEPLOYMENT         = '<AZURE_OPENAI_CHATGPT_DEPLOYMENT>'
$env:AZURE_TENANT_ID        = '<TENANT_ID>'
$env:AZURE_TOKEN_CREDENTIALS = 'AzureDeveloperCliCredential'   # sign in through azd only, never the ambient az login

uv run --no-project --isolated --with-requirements infra/scripts/requirements.txt python infra/scripts/seed_data.py
```

### Step 7: the cookbook settings

Create `.upstream/iq-series/Foundry-IQ/<episode>/cookbook/.env` for each episode with these lines. Episode 2 also needs `BLOB_CONNECTION_STRING` and `BLOB_CONTAINER_NAME` for a storage account of your own; those hold a secret, so keep that file out of Git.

```text
SEARCH_ENDPOINT=<AZURE_AI_SEARCH_SERVICE_ENDPOINT>
AOAI_ENDPOINT=<AZURE_OPENAI_ENDPOINT>
AOAI_EMBEDDING_MODEL=text-embedding-3-large
AOAI_EMBEDDING_DEPLOYMENT=<AZURE_OPENAI_EMBEDDING_DEPLOYMENT>
AOAI_GPT_MODEL=<AZURE_OPENAI_CHATGPT_MODEL_NAME>
AOAI_GPT_DEPLOYMENT=<AZURE_OPENAI_CHATGPT_DEPLOYMENT>
FOUNDRY_PROJECT_ENDPOINT=<FOUNDRY_PROJECT_ENDPOINT>
FOUNDRY_MODEL_DEPLOYMENT_NAME=<AZURE_AI_MODEL_DEPLOYMENT_NAME>
FOUNDRY_PROJECT_RESOURCE_ID=<AZURE_AI_PROJECT_ID>
AZURE_AI_SEARCH_CONNECTION_NAME=azure-ai-search-connection
```

### Step 8: verify

Run the smoke test from the Deep Dive folder, or step through the notebooks yourself.

```powershell
cd ../iqdeepdive
.\.venv\Scripts\python ..\..\scripts\live\smoke_test.py --env-file .env      # Windows; use .venv/bin/python elsewhere
```

| Check by hand | Where |
|---|---|
| The knowledge bases exist | Azure portal: your AI Search service, Knowledge bases. Expect `contoso-company-kb-minimal`, `contoso-company-kb-low` and `earth-knowledge-base` |
| The Fabric items exist | Fabric portal: the `ContosoDIYWorkspace` workspace. Expect two lakehouses, an ontology, a graph, a semantic model, a report and a data agent |
| Foundry IQ answers | Open `notebooks/foundryiq-mcp.ipynb` and ask the role question from [13](./13-live-deployment.md#what-the-live-data-returns) |
| Fabric IQ answers | Open `notebooks/fabriciq-ontology-mcp.ipynb` and ask the hammer stock and supplier questions |

### Step 9: Work IQ and Web IQ (optional)

Microsoft's sample does not deploy these two for the live app, so this step is yours. The script does the same with `-Action WorkIqSetup`, `-Action SignIn`, `-Action WebIqSetup` and `-Action WebIqKey`; [13](./13-live-deployment.md#set-up-work-iq) explains why each one is needed and what it costs.

```powershell
# Work IQ, from .upstream/iqdeepdive after step 5. The identity needs the Global Administrator or Cloud Application
# Administrator role. The sample's script tries the Azure CLI first and then azd, so Phase 0 matters here.
.\.venv\Scripts\python infra\create-workiq-entra.py --apply           # use .venv/bin/python elsewhere
.\.venv\Scripts\python ..\..\scripts\live\workiq_auth.py --env-file .env   # sign in once as yourself; add --device-code without a browser

# Web IQ, the account (Microsoft Learn: "Deploy with the Azure CLI")
az provider register --namespace Microsoft.WebIQ --wait --subscription <SUBSCRIPTION_ID>
$account = @{ location = "global"; kind = "WebIQ.Grounding"; sku = @{ name = "G3" }; properties = @{ statisticsEnabled = $false } } | ConvertTo-Json -Depth 10 -Compress
az resource create --subscription <SUBSCRIPTION_ID> --resource-group <RESOURCE_GROUP> --name <ACCOUNT_NAME> `
  --resource-type "Microsoft.WebIQ/accounts" --api-version 2026-06-01-preview --is-full-object --properties $account
```

| Still done in a portal | Where |
|---|---|
| A billing path for Work IQ | Microsoft 365 admin center: Copilot, Cost management. Select an Azure subscription and add a spending policy that includes Work IQ for your user |
| The three seed emails | Send them to yourself from Outlook ([13](./13-live-deployment.md#seed-the-work-iq-mailbox)) |
| The Web IQ key | `https://webiq.microsoft.ai/`: connect the account by its resource ID, then Profile Management, Authentication, Create API Key. Add it to `.env` as `WEB_IQ_KEY` and keep that file out of Git |

Then run `smoke_test.py --env-file .env --only work` and `--only web`. If Web IQ answers "not enabled for your subscription" when you create the account, it has to be enabled for the subscription first; ask your Microsoft account representative.

## Path B: portal-only quickstarts

If you cannot run any tooling, or want one small segment, Microsoft publishes portal-based quickstarts with their own sample data. They are smaller than the full sample, so the numbers in this pattern's click-through will not appear.

| | Quickstart | What you get | Status |
|---|---|---|---|
| <img src="./assets/icons/foundry-iq.svg" width="24" alt=""/> | [Foundry IQ portal quickstart](https://learn.microsoft.com/en-us/azure/search/get-started-portal-agentic-retrieval) | A knowledge base over NASA's Earth at Night documents, built in the Azure portal | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | [Ontology tutorial](https://learn.microsoft.com/en-us/fabric/iq/ontology/tutorial-0-introduction) with sample data from [microsoft/fabric-samples](https://github.com/microsoft/fabric-samples/tree/main/docs-samples/iq/ontology/new-experience) | A small ontology of a fictional retailer in a Fabric workspace | ![Preview](./assets/badges/preview.svg) |

## Stop the billing and clean up

```powershell
# From .upstream/iqdeepdive
azd down -e iq-showcase --force --purge --no-prompt

# Suspend a capacity you already had
az rest --method post --url "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<CAPACITY_RG>/providers/Microsoft.Fabric/capacities/<CAPACITY_NAME>/suspend?api-version=2023-11-01"
```

Delete the `ContosoDIYWorkspace` workspace in the Fabric portal (Workspace settings, Remove this workspace); `azd down` does not remove items the sample's scripts created. Pausing a capacity stops its compute billing, but OneLake storage keeps billing until the workspace is deleted ([13](./13-live-deployment.md#cost-pause-and-clean-up)).

---

Next: [README](../README.md) →

*Last updated: 2026-12-22*
