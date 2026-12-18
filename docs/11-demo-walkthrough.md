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

![Offline](./assets/badges/offline.svg) ![Synthetic](./assets/badges/synthetic.svg) ![Static only](./assets/badges/static-only.svg)

This is a script for presenting Microsoft IQ with the offline click-through: ten steps, what to say at each one, what the audience should see, and how to answer the questions that usually follow. It works as a 10-minute overview or a 30-minute session, and it can be forwarded on its own. Every example in the click-through is synthetic, and the page says so on every step.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/file.svg" width="24" alt=""/> | The story | One business question needs four kinds of context, and an agent asks each IQ the part it is best at. |
| <img src="./assets/icons/gear.svg" width="24" alt=""/> | Format | Ten steps in the browser: [`samples/click-through/index.html`](../samples/click-through/index.html). |
| <img src="./assets/icons/policy.svg" width="24" alt=""/> | The point | The agent cites each lane, and a person approves every action. |
| <img src="./assets/icons/alerts.svg" width="24" alt=""/> | The caution | Statuses vary by path and several sources are previews. Say so. |

## The story as a step diagram

[![One question, four IQs](./assets/one-question-four-iqs.png)](./assets/one-question-four-iqs.png)

<sub>Editable source: [`assets/one-question-four-iqs.drawio`](./assets/one-question-four-iqs.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

## Run of show

Press `N` on any step to see these notes on screen. Times are for the 30-minute version; the 10-minute version is marked in the last column.

| Step | Title | Say | The audience sees | Time | 10 min |
|---|---|---|---|---|---|
| **1** | Meet the four IQs | "Microsoft IQ is one intelligence layer with four complementary capabilities. Everything here is synthetic." | Four idle lane cards and the Microsoft IQ definition | 3 | Yes |
| **2** | A business question arrives | Read the question aloud. "The user's identity travels with it." | The question; all lanes idle | 2 | Yes |
| **3** | The agent plans | "One sub-question per IQ, each matched to what that IQ is good at." | Four sub-questions with colour-coded chips | 3 | Yes |
| **4** | Work IQ: how people work | "Mail, meetings, files and people, limited to what this user can open." | Evidence cards with citation chips and a permissions note | 3 | Brief |
| **5** | Fabric IQ: the live state of the business | "Walk the graph left to right. The rule is plain language and the agent applies it. The reroute is a governed action that needs approval." | An entity graph, a rule, live facts and a gated action | 4 | Brief |
| **6** | Foundry IQ: policies with citations | "Each passage carries a citation. The end-user identity must be passed through for trimming." | Policy passages with citation chips | 3 | Brief |
| **7** | Web IQ: fresh outside context | "The publishers are fictional. Note the timestamps: freshness is the point. Web IQ returns evidence, not the answer." | Two timestamped results with provenance | 2 | Brief |
| **8** | One grounded answer | "Every point cites its evidence. Every action waits for a person." Click Approve, Edit or Decline. | A summary, cited points, three gated actions and a toast saying nothing was sent | 4 | Yes |
| **9** | Under the hood | "Two documented patterns: fan out, or one Foundry IQ knowledge base that reaches the others. Status varies by surface." | Patterns A and B with protocol chips | 4 | Skip |
| **10** | Takeaways | One takeaway per IQ, then point to the public documentation. | Four takeaways and doc links | 2 | Yes |

> [!TIP]
> For a technical audience, spend the saved time on step 9 and then open [10 - Working together](./10-working-together.md) to show the integration matrix.

## Expected result and proof per step

| Step | Expected on screen | Proof you can point to |
|---|---|---|
| 3 | Four sub-questions | Each one names one IQ |
| 4 | Four evidence cards | Each has a citation chip such as `[W1]` |
| 5 | An entity graph with live values | A natural-language rule and a gated action |
| 6 | Three policy passages | Each has a citation chip and a source line |
| 7 | Two web results | Each has a "published ... ago" timestamp |
| 8 | Three cited points and three actions | Clicking an action shows the "Simulated" toast |

## Questions you will get

| Question | Short answer | Where it is documented |
|---|---|---|
| Do we need all four IQs? | No. Use the one your question needs and combine them when the answer needs more than one kind of context. | [10](./10-working-together.md) |
| Can the agent see more than the user can? | It should not, but it depends on setup: Work IQ is user-scoped, Fabric data agents run as the requesting user, operations agents use their creator's permissions, and Foundry IQ needs configured ACLs and the user token. Without the token, permission-enabled sources return results unfiltered, so test with a user who should not see an item. | [01](./01-architecture.md#trust-boundaries) |
| Is Work IQ just Microsoft Graph? | No. Work IQ's Microsoft 365 resource paths map to Graph endpoints, and it adds agent-ready grounding, tools and governance. Keep Graph for exact records or a fixed schema. | [06](./06-work-iq.md#work-iq-and-microsoft-graph) |
| Where do ontology rules run? | Rules are natural-language definitions. The ontology does not run them or execute actions; the agent applies them. | [07](./07-fabric-iq.md#ontology-in-practice) |
| Can one knowledge base reach the other IQs? | Yes for Work IQ, the Fabric ontology and data agent, an MCP server and the web, but most of those sources are ![Preview](./assets/badges/preview.svg). | [08](./08-foundry-iq.md), [10](./10-working-together.md#pattern-b-one-foundry-iq-knowledge-base) |
| What does Web IQ log, and where does the data go? | Requests are logged, there is no Private Link and no EU Data Boundary commitment. | [09](./09-web-iq.md#privacy-and-compliance) |
| What is generally available? | It depends on the path. Quote the surface and the page date. | [10](./10-working-together.md#where-each-iq-is-documented-to-work) |

## Do not show

> [!CAUTION]
> Do not present the click-through as product output. Do not promise general availability for a path the matrix marks as preview. Do not quote prices; link the current pricing or billing page. Do not paste tenant, subscription or capacity identifiers into slides or chat.

## Presenter checklist

| Before | During | After |
|---|---|---|
| Open the page and press `R` to reset | Say "synthetic" at least once on step 1 | Note which statuses you quoted, with the date |
| Check your display at 1280 px or wider | Pause on the citation chips in steps 4 to 8 | Agree one IQ, one question and one owner for a live follow-up |
| Decide whether you will go live for any IQ ([03](./03-run-the-demo.md)) | Use `N` for notes if you are presenting from the same screen | Keep identifiers in `demo-ids.local.json` only |

- [ ] I rehearsed offline end to end.
- [ ] I know which paths are previews and can say so without notes.
- [ ] If I am going live, I deployed and tested the sample data the day before ([13](./13-live-demo-data.md)).
- [ ] I have the three public starting links ready: the [Microsoft IQ documentation](https://learn.microsoft.com/en-us/microsoft-iq/), the [Microsoft IQ Series](https://github.com/microsoft/iq-series) and the [IQ Deep Dive](https://github.com/microsoft/iqdeepdive).

---

Next: [12 - Configuration reference](./12-configuration-reference.md) →

*Last updated: 2026-12-18*
