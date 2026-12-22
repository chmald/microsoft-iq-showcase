[README](../README.md) › [Documentation map](../README.md#documentation-map) › 03 Run the demo

# 03 - Run the demo: offline or live

<p>
<img src="./assets/icons/file.svg" width="40" alt="Click-through page"/>&nbsp;
<img src="./assets/icons/copilot.svg" width="40" alt="Microsoft 365 Copilot"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/gear.svg" width="40" alt="Setup"/>
</p>

![Offline](./assets/badges/offline.svg) ![Microsoft sample data](./assets/badges/sample-data.svg) ![One command](./assets/badges/one-command.svg) ![Docs and click-through](./assets/badges/docs-first.svg)

This page tells you how to run the demo four ways: the offline click-through that needs nothing, a live run on Microsoft's public sample data that one script deploys into your own tenant, the live app that asks the four real IQs one question, or a live walkthrough where you show a real IQ on your own data. The offline path provisions nothing. The one-command path runs Microsoft's own deployment templates at pinned commits, so you deploy what Microsoft publishes, with a tenant check in front and a smoke test behind. Each IQ also has first-party quickstarts, and this page points to them instead of copying them.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/file.svg" width="24" alt=""/> | Offline | Open `samples/click-through/index.html` in a browser. Ten steps, illustrative data, no network. |
| <img src="./assets/icons/dev-console.svg" width="24" alt=""/> | Live on Microsoft's sample data | `./scripts/live/live-demo.ps1 -Action Deploy` creates one Foundry project, one Search service and one Fabric workspace. [13](./13-live-deployment.md) has the details, [13b](./13b-manual-deployment.md) the same steps by hand. |
| <img src="./assets/icons/foundry-models.svg" width="24" alt=""/> | The live app | `./scripts/live/live-demo.ps1 -Action App` asks Work IQ, Fabric IQ, Foundry IQ and Web IQ one question and shows each answer with its evidence. [14](./14-live-app.md) has the steps for Work IQ and Web IQ. |
| <img src="./assets/icons/users.svg" width="24" alt=""/> | Live on your own data | Pick the IQs worth showing, run the pre-flight checks in [04](./04-testing.md), then follow each product's quickstart. |
| <img src="./assets/icons/policy.svg" width="24" alt=""/> | Never mix | Do not present click-through output as live product output. |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Sign-in | Sign in to the intended tenant before any live step, and check it. |

## Choose a path

[![Run the demo flow](./assets/run-the-demo-flow.png)](./assets/run-the-demo-flow.png)

<sub>Editable source: [`assets/run-the-demo-flow.drawio`](./assets/run-the-demo-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Criteria | Offline click-through | Live on Microsoft's sample data | Live on your own data |
|---|---|---|---|
| Needs | A browser | An Azure subscription where you are Owner, model quota, PowerShell 7, git, uv, azd; Fabric capacity for Fabric IQ | Licences, capacity, roles and sign-in per IQ ([02](./02-prerequisites.md)) |
| Preparation | None | About 30 minutes for the first deployment, mostly waiting (measured: [13](./13-live-deployment.md#how-long-it-takes)) | Hours to days, depending on the IQ |
| Cost | None | Billable resources until you pause or tear down | Depends on your resources |
| Risk | None | Previews, quota, tenant settings | Feature maturity, quotas, empty results, billing |
| What it proves | The concept and how the IQs divide the work | That the story's numbers come back from real services, and that your tenant can run them | That your own data and permissions behave as described |
| Best for | First conversations, rehearsal, workshops without tenant access | Technical follow-ups, hands-on sessions, anything that must be real | A customer-specific proof |
| **Recommendation** | **Start here** | **Use after the concept lands, for one live segment** | **After the sample data works** |

## Run the offline click-through

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/file.svg" width="28" alt=""/> | Open `samples/click-through/index.html` from the project folder in Microsoft Edge or Chrome. The page works from `file://`. | ☐ The page shows "Step 1 of 10" and an "Illustrative" notice |
| **2** | <img src="./assets/icons/gear.svg" width="28" alt=""/> | Move with the buttons or the keyboard (table below). | ☐ Each step highlights one IQ lane |
| **3** | <img src="./assets/icons/users.svg" width="28" alt=""/> | Press `N` to show presenter notes for the step. | ☐ Notes appear without changing the audience view |
| **4** | <img src="./assets/icons/code.svg" width="28" alt=""/> | Deep-link a step by appending `#step=3` to the address. | ☐ The page opens on that step |
| **5** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | On the answer step, click Approve, Edit or Decline to show the approval gate. | ☐ A toast says nothing was sent or changed |

| Key | Action |
|---|---|
| `→` or the Next button | Next step |
| `←` or the Back button | Previous step |
| `Home` / `End` | First or last step |
| `1` to `9`, `0` | Jump to step 1 to 9, or step 10 |
| `N` | Toggle presenter notes |
| `R` | Reset to step 1 |

<details><summary><b>If scripts or icons do not load from file://</b></summary>

Some locked-down browsers restrict local files. Serve the project folder instead and open the page from the local address:

```powershell
python -m http.server 8080
# then open http://localhost:8080/samples/click-through/index.html
```

Run it from the repository root so the `../../docs/assets/icons` paths resolve.

</details>

### What it looks like

| Plan | Fabric IQ | Answer |
|---|---|---|
| [![The agent plans](./assets/click-through-plan.png)](./assets/click-through-plan.png) | [![Fabric IQ lane](./assets/click-through-fabric.png)](./assets/click-through-fabric.png) | [![Grounded answer](./assets/click-through-answer.png)](./assets/click-through-answer.png) |

> [!NOTE]
> The three screenshots are from the offline click-through, not from a Microsoft product. Its numbers come from Microsoft's public sample data, which is why a live deployment of that data can return the same answers.

## Run the live demo on Microsoft's sample data

One script, `scripts/live/live-demo.ps1`, deploys the story's data into your own tenant. It runs Microsoft's two public sample repositories at pinned commits, in one Foundry project, one Azure AI Search service and one Fabric workspace, and it refuses to start unless the Azure Developer CLI (azd) is signed in to the tenant you named. The script is read-only until you ask it to `Deploy`.

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/entra-id.svg" width="28" alt=""/> | Sign in with azd to your demo tenant, not a customer's or a corporate one. | ☐ `azd auth login --tenant-id <TENANT_ID>` finished |
| **2** | <img src="./assets/icons/folder.svg" width="28" alt=""/> | Copy `demo-ids.template.json` to `demo-ids.local.json` and set `tenant.tenantId` and `tenant.subscriptionId`. | ☐ `git check-ignore -v demo-ids.local.json` prints a rule |
| **3** | <img src="./assets/icons/code.svg" width="28" alt=""/> | Read what will happen. This makes no network calls. | ☐ The plan shows your tenant and subscription, masked |
| **4** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | Run the read-only preflight. | ☐ No `FAIL` rows |
| **5** | <img src="./assets/icons/storage.svg" width="28" alt=""/> | Deploy. The Fabric capacity and the Azure resources start billing. | ☐ "Deployed in N minutes" |
| **6** | <img src="./assets/icons/gear.svg" width="28" alt=""/> | Run the smoke test. | ☐ Every Foundry IQ, Fabric data and ontology check passes; each skipped row names its reason |
| **7** | <img src="./assets/icons/cost-management.svg" width="28" alt=""/> | Pause the Fabric capacity when you stop, or tear everything down. | ☐ The capacity is `Paused` |

```powershell
azd auth login --tenant-id <TENANT_ID>

Copy-Item demo-ids.template.json demo-ids.local.json   # then set tenant.tenantId and tenant.subscriptionId
git check-ignore -v demo-ids.local.json

./scripts/live/live-demo.ps1 -Action Plan
./scripts/live/live-demo.ps1 -Action Check
./scripts/live/live-demo.ps1 -Action Deploy
./scripts/live/live-demo.ps1 -Action Test

./scripts/live/live-demo.ps1 -Action Pause      # stop Fabric billing between sessions
./scripts/live/live-demo.ps1 -Action Teardown   # delete everything
```

> [!IMPORTANT]
> The deployment covers Foundry IQ and Fabric IQ. **Work IQ** and **Web IQ** need steps that only you can do (a billing plan, your sign-in and three emails for Work IQ; a key from the Web IQ Developer Portal), so the smoke test skips their checks, with the reason, until you add them. The Fabric ontology needs a tenant setting that only a Fabric administrator can switch on; without it `Deploy` finishes with exit code 2 and a warning, and the ontology checks are skipped. [13](./13-live-deployment.md) explains what is deployed, what is tested and how to add those lanes. If you cannot run PowerShell or azd, [13b](./13b-manual-deployment.md) shows the same deployment with plain commands and the portal.

## Run the live app

After the deployment, one more command opens a page that asks all four IQs the same question and shows what each returned. It starts with only Foundry IQ and Fabric IQ ready and says what the other two still need, so you can run it at once and add Work IQ and Web IQ later. [14 - The live app](./14-live-app.md) lists every step in order, including the Work IQ and Web IQ setup and the clean-up, and describes the page, its safety rules and how to retarget it.

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/dev-console.svg" width="28" alt=""/> | Start it. A page opens at `http://localhost:8787/`. | ☐ Each IQ shows its state: ready, sign in, or not set up |
| **2** | <img src="./assets/icons/users.svg" width="28" alt=""/> | Choose the story and press **Ask the IQs**. Allow about 40 seconds. | ☐ Each lane returns evidence with its source, and one cited answer appears |
| **3** | <img src="./assets/icons/policy.svg" width="28" alt=""/> | Open **Verify** and run the checks for each IQ. | ☐ No row fails; a skipped row names what is missing |

```powershell
./scripts/live/live-demo.ps1 -Action App
```

> [!WARNING]
> The Work IQ lane shows your own mail once you have signed in. Use a test user when anyone else can see the screen.

## Go live on your own data, one IQ at a time

| IQ | Fastest official path | What you can show |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | [Add Work IQ to a Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-work-iq), try the [Work IQ CLI](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/cli), or use the [Work IQ tool in Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/work-iq) | An agent answering from the signed-in user's own mail, meetings and files, with citations |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | [Fabric IQ MCP](https://learn.microsoft.com/en-us/fabric/iq/connectors/fabric-iq-mcp) over a Power BI semantic model (![GA](./assets/badges/ga.svg)), or the [ontology tutorial](https://learn.microsoft.com/en-us/fabric/iq/ontology/tutorial-0-introduction) (![Preview](./assets/badges/preview.svg)) | Live business state, and an ontology with entities, relationships and a rule |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | [Connect an agent to a knowledge base](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect) after creating one in the Foundry portal or with the [portal quickstart](https://learn.microsoft.com/en-us/azure/search/get-started-portal-agentic-retrieval) | A cited answer from your documents, and a user who should not see a document not seeing it |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | [Deploy Web IQ in the Azure portal](https://learn.microsoft.com/en-us/web-iq/get-started/deploy-azure-portal), then the [quickstart](https://learn.microsoft.com/en-us/web-iq/get-started/quickstart) | Fresh, timestamped results with provenance |

> [!TIP]
> Want sample data without running anything yourself? [13 - Live deployment](./13-live-deployment.md) deploys Microsoft's IQ Deep Dive and IQ Series sample data with one script and explains what each lane returns.

> [!WARNING]
> Use a non-production tenant for live segments. Previews have no SLA, some paths bill by usage, and several results are trimmed to the signed-in user, so an empty answer is not proof that the feature is broken.

## Phase 0: authenticate to the right tenant

Any live step must target the tenant and subscription you intend. Your accounts drift when you work across tenants, so verify them every time. Two tools are involved, and each keeps its own sign-in:

| Tool | Used for | Sign in and verify |
|---|---|---|
| <img src="./assets/icons/gear.svg" width="20" alt=""/> Azure Developer CLI (`azd`) | `live-demo.ps1` and the Microsoft samples. The script checks the tenant for you: `-Action Check` fails if azd's token is for another tenant | `azd auth login --tenant-id <TENANT_ID>` |
| <img src="./assets/icons/dev-console.svg" width="20" alt=""/> Azure CLI (`az`) | The manual commands in [13b](./13b-manual-deployment.md) and your own Azure CLI steps | `az login --tenant <TENANT_ID>`, `az account set --subscription <SUBSCRIPTION_ID>`, then `az account show --query "{tenant:tenantId, subscription:id, user:user.name}" -o table` |

- [ ] The tenant and subscription shown match the environment you plan to use.
- [ ] Identifiers are recorded in `demo-ids.local.json` (copied from [`demo-ids.template.json`](../demo-ids.template.json)), which Git ignores.

> [!IMPORTANT]
> Record which path and which status you showed, with the date, so a follow-up can start from the same place. Status lines move quickly.

---

Next: [04 - Testing](./04-testing.md) →

*Last updated: 2026-12-22*
