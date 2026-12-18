# Icon sources and terms

Every icon in this folder is an official Microsoft product icon, except one neutral glyph drawn for this pattern. The files are renamed to stable kebab-case keys so the docs (`<img src=".../icons/<key>.svg">`), the diagrams (`iconKey=<key>`) and the click-through page (`icons/<key>.svg`) can refer to them by name. Only the icons this pattern uses are kept.

## Sources and terms

| Set | Source | Used for |
|---|---|---|
| Azure Architecture Icons V24 (July 2026) | [Azure icons](https://learn.microsoft.com/en-us/azure/architecture/icons/) | Azure services, Foundry products and generic glyphs (25 icons) |
| Azure Architecture Icons V25 | [Azure icons](https://learn.microsoft.com/en-us/azure/architecture/icons/) | The Foundry IQ icon (1 icon) |
| Microsoft Entra architecture icons (October 2023) | [Microsoft Entra architecture icons](https://learn.microsoft.com/en-us/entra/architecture/architecture-icons) | Microsoft Entra ID (1 icon) |
| Microsoft Fabric icons | [Fabric product, experience, and item icons](https://learn.microsoft.com/en-us/fabric/fundamentals/icons) | Fabric, OneLake, agents, graph, planning, semantic model, lakehouse, Power BI, Purview and Copilot (11 icons) |
| Microsoft 365 architecture icons | [Microsoft 365 architecture icons and templates](https://learn.microsoft.com/en-us/microsoft-365/solutions/architecture-icons-templates) | Mail, calendar, files, people, audience and search (6 icons) |
| Microsoft Power Platform icons | [Microsoft Power Platform icons](https://learn.microsoft.com/en-us/power-platform/guidance/icons) | Agent 365, Copilot Studio and Dataverse (3 icons) |
| Authored for this pattern | This pattern | `web-globe.svg`, a neutral globe (1 icon) |

> [!IMPORTANT]
> The source pages say Microsoft permits these icons in architectural diagrams, training materials or documentation. They ask you not to crop, flip or rotate the icons, not to distort or change their shape, and not to use Microsoft product icons to represent your own product or service. Check the page for each set before you reuse an icon outside this pattern.

> [!NOTE]
> The official sets used here include an icon for Foundry IQ but none for Work IQ, Fabric IQ, Web IQ or Microsoft IQ itself. The pattern therefore uses neighbouring product icons (Microsoft 365 people, Fabric) as visual cues and a neutral globe for Web IQ. They are cues, not official IQ logos. The globe is not a Microsoft product icon and is covered by the pattern's [MIT licence](../../../LICENSE).

> [!NOTE]
> The Fabric icons come from Microsoft's `@fabric-msft/svg-icons` package, version 6.1.0, which is MIT licensed (Copyright (c) 2025 Microsoft Corporation).

## Catalog

### Azure Architecture Icons V24

| Icon | Key | Product | Source file |
|---|---|---|---|
| <img src="./ai-search.svg" width="32" alt="Azure AI Search"/> | `ai-search` | Azure AI Search | `10044-icon-service-Cognitive-Search.svg` |
| <img src="./alerts.svg" width="32" alt="Alerts"/> | `alerts` | Alerts | `00002-icon-service-Alerts.svg` |
| <img src="./api-management.svg" width="32" alt="API Management"/> | `api-management` | API Management | `10042-icon-service-API-Management-Services.svg` |
| <img src="./app-registrations.svg" width="32" alt="App registrations"/> | `app-registrations` | App registrations | `10232-icon-service-App-Registrations.svg` |
| <img src="./code.svg" width="32" alt="Code"/> | `code` | Code (generic) | `10787-icon-service-Code.svg` |
| <img src="./cost-management.svg" width="32" alt="Cost Management"/> | `cost-management` | Cost Management | `10019-icon-service-Cost-Management.svg` |
| <img src="./dev-console.svg" width="32" alt="Dev Console"/> | `dev-console` | Dev Console (generic) | `10796-icon-service-Dev-Console.svg` |
| <img src="./enterprise-applications.svg" width="32" alt="Enterprise applications"/> | `enterprise-applications` | Enterprise applications | `10225-icon-service-Enterprise-Applications.svg` |
| <img src="./entra-roles.svg" width="32" alt="Entra roles and administrators"/> | `entra-roles` | Entra roles and administrators | `10340-icon-service-Entra-Identity-Roles-and-Administrators.svg` |
| <img src="./file.svg" width="32" alt="File"/> | `file` | File (generic) | `10800-icon-service-File.svg` |
| <img src="./folder.svg" width="32" alt="Folder"/> | `folder` | Folder (generic) | `10802-icon-service-Folder-Blank.svg` |
| <img src="./foundry.svg" width="32" alt="Microsoft Foundry"/> | `foundry` | Microsoft Foundry | `035746832-icon-service-AI-Foundry.svg` |
| <img src="./foundry-agent-service.svg" width="32" alt="Foundry Agent Service"/> | `foundry-agent-service` | Foundry Agent Service | `038470523-icon-service-Foundry-Agent-Service.svg` |
| <img src="./foundry-models.svg" width="32" alt="Foundry Models"/> | `foundry-models` | Foundry Models | `038470614-icon-service-Foundry-Models.svg` |
| <img src="./foundry-project.svg" width="32" alt="Foundry project"/> | `foundry-project` | Foundry project | `036509415-icon-service-Foundry-Project.svg` |
| <img src="./gear.svg" width="32" alt="Gear"/> | `gear` | Gear (generic) | `10805-icon-service-Gear.svg` |
| <img src="./key-vault.svg" width="32" alt="Key Vault"/> | `key-vault` | Key Vault | `10245-icon-service-Key-Vaults.svg` |
| <img src="./monitor.svg" width="32" alt="Azure Monitor"/> | `monitor` | Azure Monitor | `00001-icon-service-Monitor.svg` |
| <img src="./policy.svg" width="32" alt="Azure Policy"/> | `policy` | Azure Policy | `10316-icon-service-Policy.svg` |
| <img src="./resource-group.svg" width="32" alt="Resource group"/> | `resource-group` | Resource group | `10007-icon-service-Resource-Groups.svg` |
| <img src="./sql-database.svg" width="32" alt="SQL Database"/> | `sql-database` | SQL Database | `10130-icon-service-SQL-Database.svg` |
| <img src="./storage.svg" width="32" alt="Storage account"/> | `storage` | Storage account | `10086-icon-service-Storage-Accounts.svg` |
| <img src="./subscription.svg" width="32" alt="Subscription"/> | `subscription` | Subscription | `10002-icon-service-Subscriptions.svg` |
| <img src="./toolbox.svg" width="32" alt="Toolbox"/> | `toolbox` | Toolbox (generic tools) | `10844-icon-service-Toolbox.svg` |
| <img src="./users.svg" width="32" alt="Users"/> | `users` | Users | `10230-icon-service-Users.svg` |

### Azure Architecture Icons V25

| Icon | Key | Product | Source file |
|---|---|---|---|
| <img src="./foundry-iq.svg" width="32" alt="Foundry IQ"/> | `foundry-iq` | Foundry IQ | `038470497-icon-service-Azure-AI-Foundry-IQ.svg` |

### Microsoft Entra architecture icons

| Icon | Key | Product | Source file |
|---|---|---|---|
| <img src="./entra-id.svg" width="32" alt="Microsoft Entra ID"/> | `entra-id` | Microsoft Entra ID | `Microsoft Entra ID color icon.svg` |

### Microsoft Fabric icons

| Icon | Key | Product | Source file |
|---|---|---|---|
| <img src="./copilot.svg" width="32" alt="Copilot"/> | `copilot` | Copilot | `copilot_48_color.svg` |
| <img src="./fabric.svg" width="32" alt="Microsoft Fabric"/> | `fabric` | Microsoft Fabric | `fabric_48_color.svg` |
| <img src="./fabric-data-agent.svg" width="32" alt="Fabric data agent"/> | `fabric-data-agent` | Fabric data agent | `data_agent_48_item.svg` |
| <img src="./fabric-graph.svg" width="32" alt="Graph in Microsoft Fabric"/> | `fabric-graph` | Graph in Microsoft Fabric | `graph_intelligence_48_color.svg` |
| <img src="./fabric-lakehouse.svg" width="32" alt="Lakehouse"/> | `fabric-lakehouse` | Lakehouse | `lakehouse_48_item.svg` |
| <img src="./fabric-operations-agent.svg" width="32" alt="Fabric operations agent"/> | `fabric-operations-agent` | Fabric operations agent | `operations_agent_48_item.svg` |
| <img src="./fabric-planning.svg" width="32" alt="Planning"/> | `fabric-planning` | Planning | `planning_48_item.svg` |
| <img src="./fabric-semantic-model.svg" width="32" alt="Semantic model"/> | `fabric-semantic-model` | Semantic model | `semantic_model_48_item.svg` |
| <img src="./onelake.svg" width="32" alt="OneLake"/> | `onelake` | OneLake | `one_lake_48_color.svg` |
| <img src="./power-bi.svg" width="32" alt="Power BI"/> | `power-bi` | Power BI | `power_bi_48_color.svg` |
| <img src="./purview.svg" width="32" alt="Microsoft Purview"/> | `purview` | Microsoft Purview | `purview_48_color.svg` |

### Microsoft 365 architecture icons

| Icon | Key | Product | Source file |
|---|---|---|---|
| <img src="./m365-audience.svg" width="32" alt="Audience"/> | `m365-audience` | People: audience | `People Audience.svg` |
| <img src="./m365-calendar.svg" width="32" alt="Calendar"/> | `m365-calendar` | Calendar | `Calendar Month.svg` |
| <img src="./m365-files.svg" width="32" alt="Files"/> | `m365-files` | Files | `Folder People.svg` |
| <img src="./m365-mail.svg" width="32" alt="Mail"/> | `m365-mail` | Mail | `Mail.svg` |
| <img src="./m365-people.svg" width="32" alt="People"/> | `m365-people` | People: team | `People Team.svg` |
| <img src="./m365-search.svg" width="32" alt="Search"/> | `m365-search` | Search | `Search.svg` |

### Microsoft Power Platform icons

| Icon | Key | Product | Source file |
|---|---|---|---|
| <img src="./agent-365.svg" width="32" alt="Microsoft Agent 365"/> | `agent-365` | Microsoft Agent 365 | `Agent365_scalable.svg` |
| <img src="./copilot-studio.svg" width="32" alt="Microsoft Copilot Studio"/> | `copilot-studio` | Microsoft Copilot Studio | `CopilotStudio_scalable.svg` |
| <img src="./dataverse.svg" width="32" alt="Dataverse"/> | `dataverse` | Dataverse | `Dataverse_scalable.svg` |

### Authored for this pattern

| Icon | Key | Purpose |
|---|---|---|
| <img src="./web-globe.svg" width="32" alt="Neutral globe"/> | `web-globe` | A neutral globe that stands in for Web IQ; not a Microsoft product icon |

*Last updated: 2026-12-18*
