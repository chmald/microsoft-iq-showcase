# Changelog

All notable changes to this pattern are recorded here. The pattern uses semantic versioning, and dates use the ISO 8601 format.

## [Unreleased]

### Fixed

- **The lakehouse table check no longer fails right after a Fabric capacity resumes.** For a while after `-Action Resume`, Fabric lists only some of a lakehouse's tables although OneLake holds every Delta table, so `FABRIC-LH-1` reported `missing: stores` on a healthy deployment (nine of eleven tables listed after a three-day pause, eight of eleven after a 20-second pause). The smoke test now lists the tables again every five seconds, for up to three minutes, and still fails if an expected table is missing after that. `--table-wait` changes the wait, and `0` lists once, as before. Checked live on 2026-12-21: after a pause and a resume the first listing was incomplete, and the check passed once it had waited seven seconds.
- **A paused Fabric capacity is skipped, not failed.** With the capacity paused, `-Action Test` reported three lakehouse failures (`could not list lakehouses`, 404), although the script and the troubleshooting page said the Fabric checks would be skipped. Fabric answers a paused capacity with the error code `CapacityNotActive`, so the lakehouse checks, and the ontology checks when an ontology exists, are now skipped with "the Fabric capacity is not running". Any other error still fails.
- **The lakehouse table check matches table names exactly.** It compared substrings, so `suppliers` counted as found when only `product_suppliers` was listed, and the wait for a complete listing could end early. Each expected table must now be listed under exactly that name, ignoring case.

## [1.1.0] - 2026-12-18

The story now runs on Microsoft's public sample data, and one script deploys that data into your own tenant. The deployment was run for real and tested; the results are below.

### Added

| Area | What shipped |
|---|---|
| One-command deployment | `scripts/live/live-demo.ps1` with `Plan`, `Check`, `Deploy`, `Test`, `Pause`, `Resume` and `Teardown`. It runs Microsoft's `microsoft/iqdeepdive` and `microsoft/iq-series` repositories at pinned commits in one environment, refuses to start unless the Azure Developer CLI is signed in to the tenant you named, and ships no infrastructure of its own |
| Smoke test | `scripts/live/smoke_test.py` and `expectations.json` judge the live knowledge bases, the lakehouse data and, when it exists, the ontology against the facts the story uses |
| Pins | `scripts/live/upstream.lock.json` pins both repositories, and the dataset commit, to full SHAs |
| Manual path | [13b - Manual deployment](./docs/13b-manual-deployment.md): the same environment with plain commands and the portal |
| Live evidence | A Live validation section in [04 - Testing](./docs/04-testing.md#live-validation) with a rendered result image, and a timing table in [13](./docs/13-live-deployment.md#how-long-it-takes) |
| Regions | Region tiers, a component availability matrix, model retirement dates and read-only verification commands in [02 - Prerequisites](./docs/02-prerequisites.md#regions-clouds-and-availability) |
| Diagrams | `live-deployment-flow`, and updated `testing-matrix`, `run-the-demo-flow`, `configuration-flow` and `live-demo-data-map` |
| Tests | `tests/test_live_scripts.py` (pins, wrapper behaviour that needs no network, the smoke test's judging logic) and `tests/test_public_safety.py` (no identifiers or machine paths in committed files); new guards in `tests/test_configuration.py` |
| Badges | Microsoft sample data, one command, manual path, live-tested, partly live-tested and not live-tested |

### Changed

- **The story.** The click-through, its three screenshots and the story diagrams now use Microsoft's sample data for a fictional home-improvement retailer: store inventory, suppliers and the HR role library. The numbers in the story (for example Seattle 30 available and Tacoma 106) are the numbers the live lakehouse returns.
- **Docs 03, 04, 05, 07, 10, 11 and 12** describe three ways to run the demo, the live results, live-deployment troubleshooting and every new setting.
- **`docs/13-live-demo-data.md` is replaced** by [13 - Live deployment](./docs/13-live-deployment.md). The old page described the sample repositories; the new one deploys them.
- **The README** gained an Azure quick start with copy-paste commands and a Live validation section.
- **Validation badges** are now per page: pages with live evidence say so, and pages that rely on documentation alone keep "Static only".

### Live validation

The deployment ran on 2026-12-18 in a demo tenant: `swedencentral`, Azure AI Search Basic, an existing Fabric F2 capacity in another region, both repositories at the pinned commits. `-Action Test` then ran against it. After the wrapper was fixed, the whole sequence ran again from nothing: `-Action Teardown`, a deleted checkout cache, a fresh identifiers file copied from the template, `-Action Plan`, `-Action Check`, `-Action Deploy` and `-Action Test`. The results below are from that clean run, and the first run gave the same ones.

| IQ | Result |
|---|---|
| Foundry IQ | Passed 3 of 3: the knowledge base exposes `knowledge_base_retrieve`, a role question returns the Chief Operating Officer from the role library, and the NASA knowledge base returns cited sources |
| Fabric IQ, lakehouse data | Passed 3 of 3: eleven Delta tables; the hammer is at 30 available in Seattle and 106 in Tacoma, with no row for three stores; supplier lead times of 12 and 3 days |
| Fabric IQ, ontology | Blocked. Fabric answered `403 FeatureNotAvailable` because the tenant setting "Users can create ontology (preview) items" was off. The graph, semantic model and report were created |
| Work IQ | Not run: needs a Microsoft 365 Copilot licence, tenant consent and seeded mail |
| Web IQ | Not run: needs a preview key |

Timings, measured from nothing: local setup about 1.5 minutes, Azure resources about 14 (Azure AI Search alone 9), Fabric items 7 to 11, the IQ Series seed 12 seconds, the smoke test about 35 seconds. A first deployment took 30 minutes end to end, including one automatic retry of the Fabric steps. `-Action Teardown` took 6.5 minutes and was checked afterwards: the resource group was gone, no soft-deleted Foundry account was left, the Fabric workspace was deleted and the shared capacity was untouched.

### Defects found by deploying, and fixed

| Finding | Effect | Fix in the wrapper |
|---|---|---|
| Microsoft's post-provision hook carries on after a failed step | `azd provision` exited 0 with Fabric items missing, or with the toolbox not finished | Reads the failed scripts from the hook's output, checks that every Fabric identifier exists, and retries up to four passes while a step can still make progress |
| Foundry rejected the toolbox's default-version update with 404 "Project not found" for about half an hour after a redeploy | The toolbox's default version was not set, and retrying inside the run only cost another Fabric pass | Reports the step, exits 2 and does not retry it. A re-run about 35 minutes after the project was created succeeded (the toolbox was also deleted once while diagnosing, so time and the deletion are both candidates). The first deployment did not hit it, the cause was not found, and only hosted agents use the toolbox |
| The pinned Fabric SDK raises `KeyError: 'status'` on a synchronous lakehouse create | The item is created, then the step crashes | The next pass takes the "already exists" path and continues |
| Microsoft's Bicep outputs overwrite the capacity settings with empty values | An existing capacity was not used | Creates or reuses the workspace itself and merges the settings back |
| The package index on the machine differs from the sample's lock file | `uv sync --locked` failed | Re-locks against your index with identical versions, then verifies |
| No native wheel for a dependency on Windows on Arm | The Python environment could not be built | Picks an x64 interpreter automatically |
| A tenant setting was off | The ontology could not be created, and retries only wasted time | Stops retrying the ontology, finishes the rest, exits 2 and names the setting |
| A failed step was reported as success | The wrapper printed "Deployed" | Checks the outcome of each step and prints what is missing |
| `-Action Plan` listed the Fabric capacity step after the azd step | The printed plan did not match what `Deploy` does | The plan lists the steps in the order `Deploy` runs them |

### Verification

Claims were checked on 2026-12-18 against Microsoft Learn and, where the service can answer, against the subscription's management APIs.

- **Models.** The management API lists `gpt-5.4` (`2026-03-05`) and `text-embedding-3-large` (`1`) with a Global Standard SKU in 21 of the 22 regions checked, and schedules their retirement for 2027-09-02 and 2028-02-09.
- **Azure AI Search.** Free and Basic tiers both support agentic retrieval. Microsoft Learn marks `eastus2` and `germanywestcentral` as in high demand for new services, and the offerings API lists no Free or Basic tier there. `norwayeast` and `southindia` have no agentic retrieval.
- **Fabric billing.** Pausing a capacity stops compute billing only. OneLake storage keeps billing, and overage that has already accumulated is charged.
- **Pricing links.** The pricing pages for Azure AI Search, Microsoft Fabric, Azure OpenAI and Microsoft Foundry were checked and corrected.
- **Search API version.** The pinned sample calls the knowledge base endpoint with `2026-05-01-preview`. Microsoft Learn now names newer versions, so the smoke test takes `--kb-api-version`.
- **Naming.** Microsoft Learn and the pricing page now title the service *Foundry IQ (Azure AI Search)*, while the Azure resource type and Microsoft's samples still say Azure AI Search. This pattern uses Azure AI Search for the resource and Foundry IQ for the capability, and says so on the pages where it matters. Revisit when the resource type and samples follow.

### Known gaps

- **Work IQ and Web IQ were not exercised live.** Their rows in the smoke test are readiness information only.
- **The ontology and data agent were not created.** The ontology checks (`FABRIC-1` to `FABRIC-4`) have never run against a live endpoint, and the ontology tool names and response handling come from Microsoft's sample notebooks. After an administrator enables the tenant setting, re-run `-Action Deploy` and `-Action Test`.
- **The manual path was not run end to end.** Its Azure CLI commands, and the `az provider show` example in the prerequisites, were not executed. The deployment script and the REST calls in the region snippet were.
- **Timings come from one run.** A busy region can be slower.
- **The script targets the Azure public cloud**, was run on Windows, and needs PowerShell 7. Azure Government, Azure operated by 21Vianet, macOS and Linux were not tested.
- **The region snippet uses a preview API** (`fetchOfferings`, `2026-09-01-preview`), so its shape can change.
- **Sample content can change.** The Fabric retail data is downloaded from a Microsoft repository's `main` branch during deployment; the smoke test fails with a clear message if the numbers change.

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
- The sample repositories described in `docs/13-live-demo-data.md` (replaced in 1.1.0 by the live deployment page) were read, not deployed. Their steps can change, and IQ Series was updated on the day it was read.

*Last updated: 2026-12-18*
