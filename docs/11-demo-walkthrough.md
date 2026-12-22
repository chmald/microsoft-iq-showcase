[README](../README.md) › [Documentation map](../README.md#documentation-map) › 11 Demo walkthrough

# 11 - Demo walkthrough: a presenter script for the click-through

<p>
<img src="./assets/icons/users.svg" width="40" alt="Presenter and audience"/>&nbsp;
<img src="./assets/icons/m365-people.svg" width="40" alt="Work IQ"/>&nbsp;
<img src="./assets/icons/fabric.svg" width="40" alt="Fabric IQ"/>&nbsp;
<img src="./assets/icons/foundry-iq.svg" width="40" alt="Foundry IQ"/>&nbsp;
<img src="./assets/icons/web-globe.svg" width="40" alt="Web IQ"/>&nbsp;
<img src="./assets/icons/policy.svg" width="40" alt="Approval gate"/>
</p>

![Offline](./assets/badges/offline.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

This is a script for presenting Microsoft IQ with the offline click-through: ten steps, what to say at each one, what the audience should see, and how to answer the questions that usually follow. It works as a 10-minute overview or a 30-minute session, and it can be forwarded on its own. The story is illustrative: it is built from Microsoft's public sample data about a fictional retailer, and the page says so on every step.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/file.svg" width="24" alt=""/> | The story | One business question needs four kinds of context, and an agent asks each IQ the part it is best at. |
| <img src="./assets/icons/storage.svg" width="24" alt=""/> | The data | Illustrative, built from Microsoft's public sample data about a fictional retailer, Zava DIY. Not live product output. |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | Format | Ten steps in the browser: [`samples/click-through/index.html`](../samples/click-through/index.html). |
| <img src="./assets/icons/policy.svg" width="24" alt=""/> | The point | The agent cites each lane, and a person approves every action. |
| <img src="./assets/icons/alerts.svg" width="24" alt=""/> | The caution | Statuses vary by path and several sources are previews. Say so. |

## The story as a step diagram

[![One question, four IQs](./assets/one-question-four-iqs.png)](./assets/one-question-four-iqs.png)

<sub>Editable source: [`assets/one-question-four-iqs.drawio`](./assets/one-question-four-iqs.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

## Run of show

Press `N` on any step to see these notes on screen. Times are for the 30-minute version; the 10-minute version is marked in the last column. The question on step 2 is: "Seattle reports the Professional Claw Hammer is out of stock. What are colleagues asking for, which stores can cover it, and who must approve an emergency reorder?"

| Step | Title | Say | The audience sees | Time | 10 min |
|---|---|---|---|---|---|
| **1** | Meet the four IQs | "Microsoft IQ is one intelligence layer with four complementary capabilities." Then: "The story is illustrative, built from Microsoft's public sample data about a fictional retailer; it is not live product output." | Four idle lane cards and the Microsoft IQ definition | 3 | Yes |
| **2** | A business question arrives | Read the question aloud. "The user's identity travels with it." | The question; all lanes idle | 2 | Yes |
| **3** | The agent plans | "One sub-question per IQ, each matched to what that IQ is good at." | Four sub-questions with colour-coded chips | 3 | Yes |
| **4** | Work IQ: how people work | "Three emails from colleagues, limited to what the signed-in user can access. They say Seattle is empty and that Bellevue and Redmond seem to have units." | Three email cards with citation chips `[W1]` to `[W3]` and a permissions note | 3 | Brief |
| **5** | Fabric IQ: the live state of the business | "An ontology links entities to lakehouse data. The agent reads the numbers; this sample ontology defines no rules or actions." Then: "Contrast with the emails: Seattle is not at zero, and Bellevue and Redmond do not stock the item." | A five-entity graph, a line on how the agent reads the data, three facts and a proposal that needs approval | 4 | Brief |
| **6** | Foundry IQ: documents with citations | "Each passage carries a citation chip. The documents name the roles that own inventory strategy and budget; they do not contain an approval policy. The end-user identity must be passed through for permission trimming." | Two role passages with citation chips and the source line | 3 | Brief |
| **7** | Web IQ: fresh outside context | "Illustrative result: live Web IQ results vary." Then: "The publishers here are fictional and the results are illustrative. Note the timestamps: freshness is the point." Web IQ returns evidence, not the answer. | Two timestamped results, each labelled illustrative, with provenance | 2 | Brief |
| **8** | One grounded answer | "Every point cites its evidence. Every action waits for a human decision." Click Approve, Edit or Decline. Then: "The emails said Seattle was empty; the data says 30 are available, so the answer asks for a shelf check as well as a reorder." | A summary, five cited points, three gated actions and a toast saying nothing was sent | 4 | Yes |
| **9** | Under the hood | "Two documented patterns: fan out, or one Foundry IQ knowledge base that reaches the others. Status varies by surface." | Patterns A and B with protocol chips | 4 | Skip |
| **10** | Takeaways | One takeaway per IQ, then point to the public documentation and to the IQ Deep Dive repository that holds the sample data. | Four takeaways and doc links | 2 | Yes |

> [!TIP]
> For a technical audience, spend the saved time on step 9 and then open [10 - Working together](./10-working-together.md) to show the integration matrix.

## Expected result and proof per step

| Step | Expected on screen | Proof you can point to |
|---|---|---|
| 3 | Four sub-questions | Each one names one IQ |
| 4 | Three email cards | Each has a citation chip such as `[W1]` and a sender |
| 5 | A graph of five entity types and three facts | Seattle: 30 available, reorder point 30. Bellevue and Redmond: not stocked |
| 6 | Two role passages | Each has a citation chip and the source line "Role library (sample HR document)" |
| 7 | Two web results | Each says "Illustrative", names a fictional publisher and shows a "published ... ago" timestamp |
| 8 | Five cited points and three actions | Clicking an action shows the "Simulated" toast |

## Live equivalent for each lane

If you go live ([13](./13-live-deployment.md)), each lane has a counterpart in Microsoft's sample, so the offline rehearsal and the live session tell the same story. The [live app](./14-live-app.md) asks all four at once.

| IQ | Live equivalent | Prompt to try |
|---|---|---|
| <img src="./assets/icons/m365-people.svg" width="20" alt=""/> **Work IQ** | The three seeded emails in a test mailbox, read through your own Work IQ sign-in | "Check my recent emails for messages about the Professional Claw Hammer. Summarize what colleagues are saying and what actions have been requested." Checked live on 2026-12-22 (`WORK-2` passed); later that day the credits ran out, so check the allowance before you present ([13](./13-live-deployment.md#work-iq-credits)) |
| <img src="./assets/icons/fabric.svg" width="20" alt=""/> **Fabric IQ** | The ontology over a lakehouse ![Preview](./assets/badges/preview.svg) | "How many Professional Claw Hammers does each store have available, and who supplies them?" Checked live against the lakehouse tables and the ontology on 2026-12-21 and 2026-12-22 ([04](./04-testing.md#live-validation)) |
| <img src="./assets/icons/foundry-iq.svg" width="20" alt=""/> **Foundry IQ** | The HR role library in the Foundry IQ knowledge base | "Which job roles are responsible for inventory strategy and budget oversight?" This adapts a question in Microsoft's own notebook, which names the sample company. |
| <img src="./assets/icons/web-globe.svg" width="20" alt=""/> **Web IQ** | Any current question, through your own Web IQ key | "Is there current news about hammer recalls or hand-tool supply delays?" Results vary. Checked live on 2026-12-22 (`WEB-1` and `WEB-2` passed, and the live app showed five dated news results) ([13](./13-live-deployment.md#set-up-web-iq)) |

> [!NOTE]
> The figures in the click-through come from the sample's own data. On 2026-12-18 the lakehouse tables of a live deployment returned the same numbers: Seattle 30 available, Tacoma 106, and suppliers with 12 and 3 day lead times. On 2026-12-21 the ontology returned them as well, in natural language, and the live app's story returned them again on 2026-12-22 with a cited answer. The repositories change, so compare them with your own deployment before you quote them live.

> [!TIP]
> **Presenting live.** Start `-Action App`, choose the story, and read the lanes left to right: Work IQ for what colleagues say, Fabric IQ for the numbers, Foundry IQ for the policy, Web IQ for the outside world. Point at a citation chip to light up its evidence. If an IQ is not set up, or Work IQ's credits have run out, say so: the lane says it too, and the answer lists it under what the IQs could not tell. Each Work IQ question spends credits, so rehearse with the Work IQ lane ticked off and check the allowance before the session ([13](./13-live-deployment.md#work-iq-credits)).

## Questions you will get

| Question | Short answer | Where it is documented |
|---|---|---|
| Do we need all four IQs? | No. Use the one your question needs and combine them when the answer needs more than one kind of context. | [10](./10-working-together.md) |
| Can the agent see more than the user can? | It should not, but it depends on setup: Work IQ is user-scoped, Fabric data agents run as the requesting user, operations agents use their creator's permissions, and Foundry IQ needs configured ACLs and the user token. Without the token, permission-enabled sources return results unfiltered, so test with a user who should not see an item. | [01](./01-architecture.md#trust-boundaries) |
| Is Work IQ just Microsoft Graph? | No. Work IQ's Microsoft 365 resource paths map to Graph endpoints, and it adds agent-ready grounding, tools and governance. Keep Graph for exact records or a fixed schema. | [06](./06-work-iq.md#work-iq-and-microsoft-graph) |
| Does the sample ontology have rules or actions? | No. It defines entity types, properties and relationships only, and there is no operations agent. In general, ontology rules are natural-language definitions that the agent applies; the ontology does not run them or execute actions. | [07](./07-fabric-iq.md#ontology-in-practice) |
| Who approves an emergency reorder? | The sample documents define no approval policy. The role library gives inventory strategy and budget to the Chief Operating Officer, so the agent proposes asking that role. Confirm the real approver in your own organization. | [08](./08-foundry-iq.md) |
| Why does the sample use three company names? | It mixes fictional names: the Fabric items say Contoso DIY, the seed emails say Zava Retail, and the HR documents say Contoso Electronics or Northwind. The click-through uses Zava DIY throughout. | [13](./13-live-deployment.md) |
| Can one knowledge base reach the other IQs? | Yes for Work IQ, the Fabric ontology and data agent, an MCP server and the web, but most of those sources are ![Preview](./assets/badges/preview.svg). | [08](./08-foundry-iq.md), [10](./10-working-together.md#pattern-b-one-foundry-iq-knowledge-base) |
| What does Web IQ log, and where does the data go? | Requests are logged, there is no Private Link and no EU Data Boundary commitment. | [09](./09-web-iq.md#privacy-and-compliance) |
| What is generally available? | It depends on the path. Quote the surface and the page date. | [10](./10-working-together.md#where-each-iq-is-documented-to-work) |

## Do not show

> [!CAUTION]
> Do not present the click-through as product output, and do not say the sample ontology has rules or actions. Do not promise general availability for a path the matrix marks as preview. Do not quote prices; link the current pricing or billing page. Do not paste tenant, subscription or capacity identifiers into slides or chat.

## Presenter checklist

| Before | During | After |
|---|---|---|
| Open the page and press `R` to reset | Say "illustrative" and "sample data" at least once on step 1 | Note which statuses you quoted, with the date |
| Check your display at 1280 px or wider; on a short screen, scroll the answer on step 8 | Pause on the citation chips in steps 4 to 8 | Agree one IQ, one question and one owner for a live follow-up |
| Decide whether you will go live for any IQ ([03](./03-run-the-demo.md)) | Use `N` for notes if you are presenting from the same screen | Keep identifiers in `demo-ids.local.json` only |

- [ ] I rehearsed offline end to end.
- [ ] I know which paths are previews and can say so without notes.
- [ ] If I am going live, I deployed and tested the sample data the day before ([13](./13-live-deployment.md)).
- [ ] If I will show Work IQ or Web IQ, I finished steps 2 to 9 of [14](./14-live-app.md#set-up-and-run-it-step-by-step), `-Action Test -RequireWorkIQ -RequireWebIQ` passed, and I will sign in as a test user, not with a mailbox I would not show.
- [ ] If I will show Work IQ, I checked that its credits and limits leave room for the session and the rehearsals ([13](./13-live-deployment.md#work-iq-credits)).
- [ ] After the session I stopped the billing: [14](./14-live-app.md#stop-sign-out-and-clean-up) lists the steps, including the two that the script cannot do (the Work IQ spending policy and the Web IQ key).
- [ ] I have the three public starting links ready: the [Microsoft IQ documentation](https://learn.microsoft.com/en-us/microsoft-iq/), the [Microsoft IQ Series](https://github.com/microsoft/iq-series) and the [IQ Deep Dive](https://github.com/microsoft/iqdeepdive).

---

Next: [12 - Configuration reference](./12-configuration-reference.md) →

*Last updated: 2026-12-22*
