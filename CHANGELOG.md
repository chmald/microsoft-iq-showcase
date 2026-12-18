# Changelog

All notable changes to this pattern are recorded here. The pattern uses semantic versioning, and dates use the ISO 8601 format.

## [1.0.0] - 2026-12-18

First release.

### Added

| Area | What shipped |
|---|---|
| Documentation | A README and 13 numbered pages: architecture, prerequisites, running the demo, testing, troubleshooting, one page for each of the four IQs, working together, a presenter walkthrough, a configuration reference and a live-demo data guide |
| Diagrams | 18 draw.io diagrams with exported PNGs, built with official Microsoft icons and status badges |
| Live demo data | A guide to the public sample data and deployment steps that Microsoft publishes for live segments (IQ Deep Dive and IQ Series): what each deploys, the prerequisites, mailbox seeding, run order, cleanup and caveats. The pattern still ships no data and deploys nothing itself |
| Click-through | An offline, ten-step page in `samples/click-through/` that answers one synthetic business question with all four IQs. It supports keyboard navigation, deep links to a step, speaker notes and a reset |
| Checks | A documentation visual lint, configuration checks, a click-through contract test and an end-to-end test that retargets the page to a second, unrelated scenario |
| Icons | A folder of the icons the pattern uses, with a [source and terms catalog](./docs/assets/icons/README.md) |

### Verification

Every product claim was checked on 2026-12-18 against the Microsoft Learn page, product site or announcement it cites. A second, independent pass then audited the claims. The findings were corrected before release:

- A blanket claim that every IQ trims results to the signed-in user was replaced with a statement for each IQ. Work IQ is user-scoped. Fabric data agents run as the requesting user, and operations agents use their creator's permissions. Foundry IQ needs configured ACLs and the user token.
- The Microsoft Foundry project and a model deployment are now described as needed only to connect agents and for model-assisted retrieval. A knowledge base can be created without a model.
- A named Web IQ scope is described as filtering only Web and News results.
- "No citation URLs" for remote Foundry IQ sources is no longer written as "no citations", because the Web source returns cited summaries.
- General availability of REST, MCP and SDK access for Web IQ is limited to the core APIs. The Commerce API is in private preview.
- Quotations were restored to Microsoft's wording.

### Source conflicts

The sources disagree in places. The pattern quotes status for each access path, with the date it was read, and treats the reference page as the contract.

| Topic | What the sources say | How the pattern handles it |
|---|---|---|
| Number of IQs | The hub, the Build and Ignite 2026 posts and the Fabric IQ overview list four. The Foundry IQ concept page, updated 2026-11-17, still says "three IQ workloads" | Counts four and notes the older wording |
| Work IQ `retrieve` | The Ignite 2026 post calls it generally available. The reference page, updated 2026-11-20, says "available in public preview" | Follows the reference page and flags the difference |
| Business Applications in Work IQ | The Ignite 2026 post calls it generally available. The documentation page lists Dynamics 365 ERP as preview | Flags the difference |
| Web IQ eligibility | The Ignite 2026 post says "now available to every Azure customer, with no waitlist". The Web IQ site says "currently available in limited access to select enterprise customers". The Web IQ FAQ says passages work for every application and full-document formats need full document access, and the IQ Deep Dive README still describes a private preview with an assigned key | Warns readers to confirm eligibility before a live segment |
| Work IQ tool count | Pages give different counts | States no count |
| Harness name | Older pages say "GitHub Copilot harness". Current Copilot Studio pages say Microsoft Copilot harness | Uses the current name and notes the older one |

### Known gaps

- The pattern is documentation and an offline click-through. It has not been run against a live tenant, and every status is as read on 2026-12-18. Statuses change, especially for previews.
- No regional availability matrix for Work IQ was found. The docs tell readers to verify availability for their own tenant.
- The click-through was checked in Microsoft Edge only. It uses `color-mix`, which needs Chromium 111 or later.
- The figures in the click-through, such as the $5,000 approval threshold and the 5% service credit, are illustrative.
- The icon sets used here include a Foundry IQ icon but none for Work IQ, Fabric IQ, Web IQ or Microsoft IQ. Neighbouring product icons and a neutral globe act as visual cues, as the [icon catalog](./docs/assets/icons/README.md) explains.
- The sample repositories described in [13 - Live demo data](./docs/13-live-demo-data.md) were read, not deployed. Their steps can change, and IQ Series was updated on the day it was read.

*Last updated: 2026-12-18*
