[README](../README.md) › [Documentation map](../README.md#documentation-map) › 07 Fabric IQ

# 07 - Fabric IQ: business meaning on top of OneLake data

<p>
<img src="./assets/icons/fabric.svg" width="40" alt="Microsoft Fabric"/>&nbsp;
<img src="./assets/icons/onelake.svg" width="40" alt="OneLake"/>&nbsp;
<img src="./assets/icons/fabric-semantic-model.svg" width="40" alt="Semantic model"/>&nbsp;
<img src="./assets/icons/fabric-graph.svg" width="40" alt="Ontology and graph"/>&nbsp;
<img src="./assets/icons/fabric-data-agent.svg" width="40" alt="Data agent"/>&nbsp;
<img src="./assets/icons/fabric-operations-agent.svg" width="40" alt="Operations agent"/>&nbsp;
<img src="./assets/icons/power-bi.svg" width="40" alt="Power BI"/>
</p>

![Fabric IQ](./assets/badges/fabric-iq.svg) ![Preview](./assets/badges/preview.svg) ![Partly live-tested](./assets/badges/partly-live-tested.svg)

Fabric IQ gives agents the live state of the business: entities, relationships, properties, actions and rules, grounded in the analytical, real-time and operational data that already lives in OneLake. This page covers its three layers, the items in the IQ workload with their status, how an ontology models a business, every documented way to reach it, and what you need to run it. Facts were read from Microsoft Learn on 2026-12-18.

## At a glance

| | Topic | One-line answer |
|---|---|---|
| <img src="./assets/icons/fabric.svg" width="24" alt=""/> | What it is | Microsoft describes it as "context on the state of your business", grounded in analytical, real-time and operational data ([overview](https://learn.microsoft.com/en-us/fabric/iq/overview)). |
| <img src="./assets/icons/onelake.svg" width="24" alt=""/> | What it builds on | OneLake for unified data, Power BI semantic models for business intelligence, ontologies for operational intelligence. |
| <img src="./assets/icons/fabric-graph.svg" width="24" alt=""/> | What is new | The IQ workload, the ontology item and Graph are ![Preview](./assets/badges/preview.svg); the Power BI path is generally available. |
| <img src="./assets/icons/code.svg" width="24" alt=""/> | How you reach it | Fabric IQ MCP (Power BI), Ontology MCP, data agents, and connectors in Microsoft 365 Copilot, Copilot Cowork, Copilot Studio and Foundry. |
| <img src="./assets/icons/entra-id.svg" width="24" alt=""/> | Who it acts as | The requesting user for data agents; the creator's delegated permissions for operations agents. |

## What Fabric IQ is

[![Fabric IQ explained](./assets/fabric-iq-explained.png)](./assets/fabric-iq-explained.png)

<sub>Editable source: [`assets/fabric-iq-explained.drawio`](./assets/fabric-iq-explained.drawio) - regenerate with `python scripts/export_diagrams.py docs/assets`.</sub>

| Layer | What it is | Delivered by |
|---|---|---|
| **Unified data** | OneLake unifies enterprise data across clouds and on-premises through shortcuts, mirroring and the OneLake catalog | OneLake, the foundation of Fabric IQ |
| **Business intelligence** | A curated analytics layer with measures, hierarchies and dimensions | Power BI semantic models |
| **Operational intelligence** | A shared, machine-understandable representation of the business that binds to live data | Ontology (![Preview](./assets/badges/preview.svg)) |

The first two layers are the data and business-intelligence foundation. The ontology is the new part: "It defines entity types, properties, relationships, rules, and metrics, and binds them to live enterprise data so people, applications, and AI agents share the same vocabulary and context" ([overview](https://learn.microsoft.com/en-us/fabric/iq/overview)).

## Items in the IQ workload

The IQ workload is itself in preview, and items can belong to several workloads.

| Item | What it does | Status |
|---|---|---|
| <img src="./assets/icons/fabric-graph.svg" width="20" alt=""/> **Ontology** | Defines a shared business vocabulary: entity types, relationships, properties and rules | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/fabric-semantic-model.svg" width="20" alt=""/> **Power BI semantic model** | Curated models with measures, hierarchies and relationships; ontologies can be generated from them | Also part of the Power BI workload |
| <img src="./assets/icons/fabric-graph.svg" width="20" alt=""/> **Graph** | Stores and queries connected data with nodes, edges and traversals; integrated with the ontology | ![Preview](./assets/badges/preview.svg) |
| <img src="./assets/icons/fabric-data-agent.svg" width="20" alt=""/> **Data agent** | A virtual analyst that answers natural-language questions grounded in semantic models and ontologies | Publishable across Microsoft 365, Foundry, Copilot Studio and custom apps |
| <img src="./assets/icons/fabric-operations-agent.svg" width="20" alt=""/> **Operations agent** | Monitors real-time data, detects anomalies and recommends or triggers governed actions | Also part of Real-Time Intelligence |
| <img src="./assets/icons/fabric-planning.svg" width="20" alt=""/> **Planning** | Planning, forecasting and reporting from one data foundation | See the planning page |

## Ontology in practice

An ontology declares what connects and why; Graph stores and traverses those connections. The Learn example traces "Order > Shipment > Temperature Sensor > Cold Chain Breach" to explain an outcome. The story in this pattern is illustrative and built from Microsoft's public sample data for a fictional retailer: its ontology has the entity types Store, Inventory, Product, Supplier and Category, joined by the relationships holds, records stock for, supplies and contains. That sample ontology defines no rules and no actions.

| Concept | What you define | Detail |
|---|---|---|
| Entity types and properties | Business nouns with typed properties | Namespaces and inheritance are supported |
| Relationships | How entities connect | Graph can project them for relationship-heavy questions |
| Rules | Business logic in natural language | The ontology "doesn't run the rule against data or execute actions"; agents apply the rule |
| Metrics | Source-owned Power BI DAX measures | Carried into the ontology context so agents reuse trusted calculations |
| Bindings | Where live data comes from | Lakehouses, eventhouses, warehouses, SQL and mirrored databases, semantic models, OneLake shortcuts; "Source data remains in the system that owns it" |

<details><summary><b>Rules versus actions</b></summary>

A rule in an ontology is a natural-language definition, for example "a product needs a reorder when its available quantity is at or below its reorder point". Agents read the rule and apply it. Operations-agent actions are separate: an action has a name, a description and optional parameters, and can invoke a notebook or a flow. The sample ontology behind this pattern defines no rules and no actions, so the click-through labels the transfer and the reorder as simulated recommendations that wait for a human decision; the ontology runs nothing.

</details>

> [!NOTE]
> The graph projection is optional: "Currently, only delta tables from lakehouses or mirrored databases are supported" ([graph projection](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-use-ontology-graph)). You can create an ontology from scratch, generate it from a Power BI semantic model, or import RDF or OWL. A built-in ontology agent proposes changes for your review.

## Ways to reach it

| Surface | What it is | Status |
|---|---|---|
| **Fabric IQ MCP** | Read-only tools to find Power BI content, inspect report and semantic-model metadata and run DAX queries; delegated OAuth; reports and semantic models only ([page](https://learn.microsoft.com/en-us/fabric/iq/connectors/fabric-iq-mcp)) | ![GA](./assets/badges/ga.svg) |
| **Ontology MCP** | An MCP server for ontologies; the endpoint is "subject to change" ([page](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-use-ontology-mcp-server)) | ![Preview](./assets/badges/preview.svg) |
| **Microsoft 365 Copilot Chat** | Power BI answers; ontologies and data agents need an explicitly published Microsoft 365 agent | ![GA](./assets/badges/ga.svg) for Power BI |
| **Copilot Cowork** | A plugin over reports and their underlying models; not ontologies or data agents ([page](https://learn.microsoft.com/en-us/fabric/iq/connectors/cowork-overview)) | ![GA](./assets/badges/ga.svg) |
| **Copilot Studio** | Semantic-model tool and the ontology connector "Fabric IQ MCP (Preview)" | ![Preview](./assets/badges/preview.svg) |
| **Foundry** | Ontology as a knowledge source and a semantic-model connection | ![Preview](./assets/badges/preview.svg) |
| **REST and SDK** | Ontology REST (create operations) and a data-agent Python SDK | ![Preview](./assets/badges/preview.svg) |

> [!IMPORTANT]
> The generally available Fabric IQ MCP "doesn't currently support Fabric ontologies or data agents". The Ontology MCP and the Copilot Studio "Fabric IQ MCP (Preview)" connector are separate, similarly named paths. Do not treat them as interchangeable.

## Prerequisites and billing

| Requirement | Applies to | Detail |
|---|---|---|
| Paid capacity | Ontology MCP and data agents | "A paid F2 or higher" Fabric capacity, or P1 and above |
| Trial capacity | Operations agents | "Trial capacities aren't supported" |
| Tenant settings | Ontology | "Users can create Fabric items" and "Users can create ontology (preview) items" ![Preview](./assets/badges/preview.svg) |
| Data agent settings | Data agents | Copilot and Azure OpenAI switches; cross-geo processing and storage outside the US or EU boundary |
| Permissions | Generating an ontology from a semantic model | Both Read and Build |
| No capacity needed | Fabric IQ MCP for Power BI | Reports and models need not be on Fabric or Premium capacity; not available in Power BI-only regions or sovereign clouds |
| Copilot licensing | Copilot Chat and Cowork | A Microsoft 365 Copilot Premium license; Cowork also needs usage-based Cowork billing ([connectors overview](https://learn.microsoft.com/en-us/fabric/iq/connectors/overview)) |
| Ontology billing | Ontology discovery | 1,000 CU-seconds per call and, at the page date, nonbillable; child Graph and Eventhouse operations and OneLake storage are billable |

## Security and governance

| Control | What the documentation says |
|---|---|
| Sharing | Sharing an ontology grants read access, not access to other items; source row-level, object-level and column security remain relevant |
| Data agents | Use the requesting user's identity and permissions; up to five data sources; chat output is capped at 25 rows and 25 columns |
| Operations agents | Use their creator's delegated permissions |
| Sensitivity labels | Copilot Chat and Cowork inherit the most restrictive label on the content used |
| Cowork limits | Data loss prevention is not currently supported, and data answers do not include citations back to the source report or model |

## Pitfalls

> [!WARNING]
> Previews "aren't meant for production use" and have no SLAs ([preview terms](https://learn.microsoft.com/en-us/fabric/fundamentals/preview)). The old ontology experience retires on 2027-01-31 per the ontology overview, so verify which experience your tenant uses.

> [!IMPORTANT]
> The ontology needs a tenant setting that only a Fabric administrator can change. In a test deployment on 2026-12-18, creating an ontology failed with `403 FeatureNotAvailable` ("The feature is not available", marked not retriable) because that setting was off. In the same workspace the lakehouse, its eleven tables, a graph model, a semantic model and a report were created without any setting change. After the setting was switched on, a deployment on 2026-12-21 created the ontology and a data agent, and the ontology answered the stock and supplier questions with the same numbers as the lakehouse. The data agent answered from its graph and semantic model but reported its ontology source as unavailable ([04](./04-testing.md#the-data-agent-and-its-ontology-source)). To learn whether your tenant allows the ontology before you deploy, see [13 - Live deployment](./13-live-deployment.md#making-sure-the-fabric-iq-items-are-in-place).

> [!CAUTION]
> Freshness wording varies: the binding guide says to refresh the ontology item for new rows, while the overview says consumers can query the live bound source. Validate freshness for the consumer you will show.

> [!TIP]
> Learn by doing: the [Lakeshore ontology tutorial](https://learn.microsoft.com/en-us/fabric/iq/ontology/tutorial-0-introduction) with sample data from [microsoft/fabric-samples](https://github.com/microsoft/fabric-samples/tree/main/docs-samples/iq/ontology/new-experience), and the four-module [Fabric IQ learning path](https://learn.microsoft.com/en-us/training/paths/get-started-fabric-iq/).

---

Next: [08 - Foundry IQ](./08-foundry-iq.md) →

*Last updated: 2026-12-21*
