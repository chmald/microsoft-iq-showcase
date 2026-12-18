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

![Offline](./assets/badges/offline.svg) ![Synthetic](./assets/badges/synthetic.svg) ![Docs and click-through](./assets/badges/docs-first.svg)

This page tells you how to run the demo: the offline click-through that needs nothing, or a live walkthrough where you show a real IQ in your own tenant. This pattern provisions no Azure or Microsoft 365 resources, so there is no deployment, no `azd` template and no infrastructure-as-code path. Each IQ already has first-party quickstarts, and this page points to them instead of copying them. For sample data and deployment steps from Microsoft's own repositories, see [13 - Live demo data](./13-live-demo-data.md).

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/file.svg" width="24" alt=""/> | Offline | Open `samples/click-through/index.html` in a browser. Ten steps, synthetic data, no network. |
| <img src="./assets/icons/users.svg" width="24" alt=""/> | Live | Pick the IQs worth showing, run the pre-flight checks in [04](./04-testing.md), then follow each product's quickstart. |
| <img src="./assets/icons/policy.svg" width="24" alt=""/> | Never mix | Do not present synthetic click-through output as live product output. |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Sign-in | Sign in to the intended tenant before any live step. |

## Choose a path

[![Run the demo flow](./assets/run-the-demo-flow.png)](./assets/run-the-demo-flow.png)

<sub>Editable source: [`assets/run-the-demo-flow.drawio`](./assets/run-the-demo-flow.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Criteria | Offline click-through | Live walkthrough |
|---|---|---|
| Needs | A browser | Licences, capacity, roles and sign-in per IQ ([02](./02-prerequisites.md)) |
| Preparation | None | Hours to days, depending on the IQ |
| Risk | None | Feature maturity, quotas, empty results, billing |
| What it proves | The concept and how the IQs divide the work | That your tenant, data and permissions behave as described |
| Best for | First conversations, rehearsal, workshops without tenant access | Technical follow-ups once the concept is accepted |
| **Recommendation** | **Start here** | **Add one IQ at a time, after the concept lands** |

## Run the offline click-through

| Step | | Action | Gate |
|---|---|---|---|
| **1** | <img src="./assets/icons/file.svg" width="28" alt=""/> | Open `samples/click-through/index.html` from the project folder in Microsoft Edge or Chrome. The page works from `file://`. | ☐ The page shows "Step 1 of 10" and a synthetic-data notice |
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
> The three screenshots are from the synthetic click-through, not from a Microsoft product.

## Go live, one IQ at a time

| IQ | Fastest official path | What you can show |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | [Add Work IQ to a Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-work-iq), try the [Work IQ CLI](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq/cli), or use the [Work IQ tool in Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/work-iq) | An agent answering from the signed-in user's own mail, meetings and files, with citations |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | [Fabric IQ MCP](https://learn.microsoft.com/en-us/fabric/iq/connectors/fabric-iq-mcp) over a Power BI semantic model (![GA](./assets/badges/ga.svg)), or the [ontology tutorial](https://learn.microsoft.com/en-us/fabric/iq/ontology/tutorial-0-introduction) (![Preview](./assets/badges/preview.svg)) | Live business state, and an ontology with entities, relationships and a rule |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | [Connect an agent to a knowledge base](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect) after creating one in the Foundry portal or with the [portal quickstart](https://learn.microsoft.com/en-us/azure/search/get-started-portal-agentic-retrieval) | A cited answer from your documents, and a user who should not see a document not seeing it |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | [Deploy Web IQ in the Azure portal](https://learn.microsoft.com/en-us/web-iq/get-started/deploy-azure-portal), then the [quickstart](https://learn.microsoft.com/en-us/web-iq/get-started/quickstart) | Fresh, timestamped results with provenance |

> [!TIP]
> Want sample data? Microsoft's IQ Deep Dive and IQ Series repositories ship sample data and deployment templates. [13 - Live demo data](./13-live-demo-data.md) summarizes what they deploy, what stays manual and what they cost you in prerequisites.

> [!WARNING]
> Use a non-production tenant for live segments. Previews have no SLA, some paths bill by usage, and several results are trimmed to the signed-in user, so an empty answer is not proof that the feature is broken.

## Phase 0: authenticate to the right tenant

Any live step that uses the Azure CLI must target the tenant and subscription you intend. The active account drifts when you work across tenants, so verify it every time. This pattern does not use `azd`; if you deploy Microsoft's sample with `azd` ([13](./13-live-demo-data.md)), verify its account the same way.

```powershell
az login --tenant <TENANT_ID>
az account set --subscription <SUBSCRIPTION_ID>
az account show --query "{tenant:tenantId, subscription:id, user:user.name}" -o table
```

- [ ] The tenant and subscription shown match the environment you plan to use.
- [ ] Identifiers are recorded in `demo-ids.local.json` (copied from [`demo-ids.template.json`](../demo-ids.template.json)), which Git ignores.

> [!IMPORTANT]
> Record which path and which status you showed, with the date, so a follow-up can start from the same place. Status lines move quickly.

---

Next: [04 - Testing](./04-testing.md) →

*Last updated: 2026-12-18*
