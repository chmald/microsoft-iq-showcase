"""Live smoke test for the Microsoft IQ showcase deployment.

Run it through ``live-demo.ps1 -Action Test``. It executes inside the sample's own locked Python
environment (it needs mcp, httpx, azure-identity and python-dotenv) and signs in with the Azure
Developer CLI, never with the ambient az login.

What it checks, against the questions and facts in ``expectations.json``:
  Foundry IQ            the Azure AI Search knowledge bases answer through their MCP endpoint, with sources.
  Fabric IQ data        the lakehouse holds the sample retail tables and the numbers the story quotes. This
                        reads the lakehouse through the Fabric and OneLake REST APIs, so it works even when
                        the ontology preview feature is switched off in your tenant.
  Fabric IQ ontology    the ontology MCP endpoint returns the same facts. Needs the ontology preview feature.
  Fabric IQ data agent  the data agent's MCP endpoint answers a question from the same data. The agent is built
                        over the ontology, and answering needs Fabric's Copilot tenant setting.
  Work IQ               the Work IQ gateway lists its tools and answers a question about the seed emails as the
                        signed-in user. Needs the Work IQ app, a saved sign-in (live-demo.ps1 -Action SignIn) and a
                        billing path for the tenant.
  Web IQ                the Web IQ API returns cited web and news results for the key in WEB_IQ_KEY.

A check whose prerequisite is missing (a setting, a preview feature the tenant has not enabled, a paused
Fabric capacity, no Work IQ sign-in, no Web IQ key) is skipped and says why; it fails only when a service
answers with the wrong content, or refuses a call that was set up. With ``--require-fabric-iq``,
``--require-work-iq`` or ``--require-web-iq`` a skipped check of that area fails as well, because a check
that could not run has not shown the area is in place.
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import io
import json
import sys
import time
from dataclasses import asdict, dataclass
from datetime import timedelta
from pathlib import Path
from typing import Callable

import iq_lanes as lanes
import workiq_auth
from iq_common import (  # noqa: E402 - shared with the live app, which sits next to this file
    FABRIC_SCOPE,
    KB_API_VERSION,
    SEARCH_SCOPE,
    agent_tool,
    azd_token,
    data_agent_arguments,
    evaluate,
    excerpt,
    load_settings,
    normalize,
    open_session,
    result_text,
    retrieve_arguments,
    setting,
    with_retries,
)

STORAGE_SCOPE = "https://storage.azure.com/.default"
FABRIC_API = "https://api.fabric.microsoft.com/v1"
ONELAKE = "https://onelake.dfs.fabric.microsoft.com"
TABLE_WAIT_SECONDS = 180
TABLE_POLL_SECONDS = 5
CAPACITY_NOT_RUNNING = ("the Fabric capacity is not running; resume it (live-demo.ps1 -Action Resume, or the Azure portal) "
                        "and run the test again")
HERE = Path(__file__).resolve().parent


@dataclass
class Outcome:
    id: str
    area: str
    name: str
    status: str = "SKIP"  # PASS, FAIL, WARN or SKIP
    detail: str = ""
    seconds: float = 0.0
    excerpt: str = ""


def build_rows(main: list[dict], check: dict, joined: list[dict] | None) -> dict[str, str]:
    """Filter the main table, join a label (and optionally a value) from a second table, return label -> value."""
    where = check.get("where", {})
    selected = [row for row in main if all(row.get(column) == wanted for column, wanted in where.items())]
    join = check["join"]
    index = {row[join["on"]]: row for row in (joined or [])}
    found = {}
    for row in selected:
        target = index.get(row[join["on"]])
        if target is not None:
            found[target[join["label"]]] = target[join["value"]] if join.get("value") else row[check["value"]]
    return found


def evaluate_rows(found: dict[str, str], check: dict) -> tuple[str, str]:
    """Compare label -> value pairs with expectRows (exact values) and expectAbsent (labels that must not appear)."""
    problems = []
    for label, expected in check.get("expectRows", {}).items():
        if label not in found:
            problems.append(f"{label}: no row")
        elif found[label] != expected:
            problems.append(f"{label}: expected {expected}, found {found[label]}")
    present = [label for label in check.get("expectAbsent", []) if label in found]
    if present:
        problems.append("should have no row: " + ", ".join(present))
    if problems:
        return "FAIL", "; ".join(problems)
    summary = ", ".join(f"{label} {value}" for label, value in check.get("expectRows", {}).items())
    absent = check.get("expectAbsent", [])
    return "PASS", summary + (f"; no row for {', '.join(absent)}" if absent else "")


def evaluate_tables(names: list[str], check: dict) -> tuple[str, str]:
    """Judge a lakehouse's table listing: every expected table must be listed under exactly that name, whatever its case."""
    if not names:
        return "FAIL", "the lakehouse lists no tables"
    listed = {name.lower() for name in names}
    missing = [table for table in check["expectAll"] if table.lower() not in listed]
    if missing:
        return "FAIL", "missing: " + ", ".join(missing)
    return "PASS", "found " + ", ".join(check["expectAll"])


async def run_foundry(checks: list[dict], timeout: int, api_version: str) -> list[Outcome]:
    endpoint = setting("AZURE_AI_SEARCH_SERVICE_ENDPOINT").rstrip("/")
    outcomes = []
    for check in checks:
        outcome = Outcome(check["id"], "Foundry IQ", check["name"])
        started = time.monotonic()
        if not endpoint:
            outcome.detail = "AZURE_AI_SEARCH_SERVICE_ENDPOINT is not set; deploy first"
            outcomes.append(outcome)
            continue
        url = f"{endpoint}/knowledgebases/{check['knowledgeBase']}/mcp?api-version={api_version}"

        async def call(check=check, url=url):
            async with open_session(url, SEARCH_SCOPE, redirects=False) as session:
                tools = (await session.list_tools()).tools
                if check["type"] == "tools":
                    return "\n".join(tool.name for tool in tools)
                tool = next((t for t in tools if t.name == "knowledge_base_retrieve"), tools[0])
                result = await session.call_tool(
                    tool.name,
                    retrieve_arguments(tool, check["queries"]),
                    read_timeout_seconds=timedelta(seconds=timeout),
                )
                if getattr(result, "isError", False):
                    raise RuntimeError(result_text(result)[:300])
                return result_text(result)

        try:
            text = await with_retries(call)
            outcome.status, outcome.detail = evaluate(text, check)
            outcome.excerpt = excerpt(text, check.get("expectAll", []) + check.get("expectAny", []))
        except Exception as error:  # noqa: BLE001
            outcome.status, outcome.detail = "FAIL", f"{type(error).__name__}: {str(error)[:200]}"
        outcome.seconds = round(time.monotonic() - started, 1)
        outcomes.append(outcome)
    return outcomes


async def run_fabric(checks: list[dict], timeout: int, skip_reason: str = "") -> list[Outcome]:
    url = setting("FABRIC_ONTOLOGY_MCP_URL")
    if url and skip_reason:
        return [Outcome(check["id"], "Fabric IQ", check["name"], "SKIP", skip_reason) for check in checks]
    outcomes = []
    available: list[str] | Exception | None = None
    if url:
        discovery = Outcome("FABRIC-0", "Fabric IQ", "Ontology endpoint answers and lists its tools")
        started = time.monotonic()

        async def discover():
            async with open_session(url, FABRIC_SCOPE, redirects=True) as session:
                return [tool.name for tool in (await session.list_tools()).tools]

        try:
            available = await with_retries(discover, attempts=3)
            discovery.status, discovery.detail = "PASS", "tools: " + ", ".join(available)
        except Exception as error:  # noqa: BLE001
            available = error
            discovery.status, discovery.detail = "FAIL", f"{type(error).__name__}: {str(error)[:200]}"
        discovery.seconds = round(time.monotonic() - started, 1)
        outcomes.append(discovery)
    for check in checks:
        outcome = Outcome(check["id"], "Fabric IQ", check["name"])
        started = time.monotonic()
        if not url:
            outcome.detail = ("FABRIC_ONTOLOGY_MCP_URL is not set, so the ontology was not created. If the deployment reported FeatureNotAvailable, "
                              "a Fabric administrator must enable the ontology preview tenant setting; see the live deployment guide")
            outcomes.append(outcome)
            continue
        if isinstance(available, Exception):
            outcome.status, outcome.detail = "FAIL", "the endpoint could not be reached"
            outcomes.append(outcome)
            continue
        if available is not None and check["tool"] not in available:
            outcome.status = "FAIL"
            outcome.detail = f"the endpoint does not expose '{check['tool']}'; it exposes: {', '.join(available)}"
            outcomes.append(outcome)
            continue

        async def call(check=check):
            async with open_session(url, FABRIC_SCOPE, redirects=True) as session:
                result = await session.call_tool(
                    check["tool"], check.get("arguments", {}), read_timeout_seconds=timedelta(seconds=timeout)
                )
                if getattr(result, "isError", False):
                    raise RuntimeError(result_text(result)[:300])
                return result_text(result)

        try:
            text = await with_retries(call, attempts=3)
            outcome.status, outcome.detail = evaluate(text, check)
            outcome.excerpt = excerpt(text, check.get("expectAll", []) + check.get("expectAny", []))
        except Exception as error:  # noqa: BLE001
            outcome.status, outcome.detail = "FAIL", f"{type(error).__name__}: {str(error)[:200]}"
        outcome.seconds = round(time.monotonic() - started, 1)
        outcomes.append(outcome)
    return outcomes


async def run_fabric_agent(checks: list[dict], timeout: int, skip_reason: str = "") -> list[Outcome]:
    """Ask the Fabric data agent questions through its MCP endpoint; it answers from the ontology, graph and semantic model."""
    url = setting("FABRIC_DATA_AGENT_MCP_URL")
    outcomes = [Outcome(check["id"], "Fabric IQ data agent", check["name"]) for check in checks]
    if not url or skip_reason:
        for outcome in outcomes:
            outcome.detail = skip_reason if url else (
                "FABRIC_DATA_AGENT_MCP_URL is not set, so the data agent was not created. The agent is built over the ontology, "
                "so a missing ontology explains it; see the live deployment guide")
        return outcomes
    for check, outcome in zip(checks, outcomes):
        started = time.monotonic()

        async def call(check=check):
            async with open_session(url, FABRIC_SCOPE, redirects=True) as session:
                tool = agent_tool((await session.list_tools()).tools)
                if tool is None:
                    raise RuntimeError("the endpoint exposes no tools")
                result = await session.call_tool(
                    tool.name, data_agent_arguments(tool, check["question"]), read_timeout_seconds=timedelta(seconds=timeout)
                )
                if getattr(result, "isError", False):
                    raise RuntimeError(result_text(result)[:300])
                return result_text(result)

        try:
            text = await with_retries(call, attempts=3)
            outcome.status, outcome.detail = evaluate(text, check)
            outcome.excerpt = excerpt(text, check.get("expectAll", []) + check.get("expectAny", []))
            if outcome.status == "FAIL" and check.get("knownGap"):
                outcome.status, outcome.detail = "WARN", f"known gap: {check['knownGap']} ({outcome.detail})"
        except Exception as error:  # noqa: BLE001
            outcome.status, outcome.detail = "FAIL", f"{type(error).__name__}: {str(error)[:200]}"
        outcome.seconds = round(time.monotonic() - started, 1)
    return outcomes


def wait_for_tables(list_names, check: dict, wait: float, interval: float, sleep=time.sleep, clock=time.monotonic) -> tuple[list[str], float]:
    """List a lakehouse's tables, and keep listing until every expected one appears, for at most ``wait`` seconds.

    For a while after a Fabric capacity resumes, the table listing is incomplete although every Delta table is
    already in OneLake, so a single listing can fail a healthy lakehouse. A table that is still missing when the
    wait is over fails the check as before. Returns the last listing and the seconds spent waiting after the first
    incomplete one (0 when the first listing was already complete).
    """
    names = list_names()
    if wait <= 0 or evaluate_tables(names, check)[0] == "PASS":
        return names, 0.0
    started, waited = clock(), 0.0
    while True:
        sleep(min(interval, wait - waited))
        names = list_names()
        waited = clock() - started
        if waited >= wait or evaluate_tables(names, check)[0] == "PASS":
            return names, waited


def capacity_not_active(response) -> bool:
    """True when Fabric says the workspace's capacity is paused: it answers 404 with the error code CapacityNotActive."""
    try:
        return response.json().get("errorCode") == "CapacityNotActive"
    except Exception:  # noqa: BLE001 - a body that is not a JSON object is some other error
        return False


def run_fabric_data(checks: list[dict], table_wait: float = TABLE_WAIT_SECONDS) -> list[Outcome]:
    """Check the lakehouse tables and the numbers the story quotes, through the Fabric and OneLake REST APIs."""
    import httpx

    workspace = setting("FABRIC_WORKSPACE_ID")
    outcomes = [Outcome(c["id"], "Fabric IQ data", c["name"]) for c in checks]
    if not workspace:
        for outcome in outcomes:
            outcome.detail = "FABRIC_WORKSPACE_ID is not set; deploy with Fabric enabled first"
        return outcomes
    fabric = {"Authorization": f"Bearer {azd_token(FABRIC_SCOPE)}"}
    storage = {"Authorization": f"Bearer {azd_token(STORAGE_SCOPE)}", "x-ms-version": "2023-11-03"}
    lakehouses: dict[str, str] = {}
    with httpx.Client(timeout=60) as client:
        try:
            listing = client.get(f"{FABRIC_API}/workspaces/{workspace}/lakehouses", headers=fabric)
            if capacity_not_active(listing):
                for outcome in outcomes:
                    outcome.status, outcome.detail = "SKIP", CAPACITY_NOT_RUNNING
                return outcomes
            listing.raise_for_status()
            lakehouses = {item["displayName"]: item["id"] for item in listing.json().get("value", [])}
        except Exception as error:  # noqa: BLE001
            for outcome in outcomes:
                outcome.status, outcome.detail = "FAIL", f"could not list lakehouses: {type(error).__name__}: {str(error)[:160]}"
            return outcomes

        def csv_rows(lakehouse_id: str, filename: str) -> list[dict]:
            response = client.get(f"{ONELAKE}/{workspace}/{lakehouse_id}/Files/{filename}", headers=storage)
            response.raise_for_status()
            return list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))

        def table_names(lakehouse_id: str) -> list[str]:
            response = client.get(f"{FABRIC_API}/workspaces/{workspace}/lakehouses/{lakehouse_id}/tables", headers=fabric)
            response.raise_for_status()
            return [table["name"] for table in response.json().get("data", [])]

        for check, outcome in zip(checks, outcomes):
            started = time.monotonic()
            lakehouse_id = lakehouses.get(check["lakehouse"])
            if not lakehouse_id:
                outcome.status, outcome.detail = "FAIL", f"lakehouse '{check['lakehouse']}' not found; found: {', '.join(lakehouses) or 'none'}"
                continue
            try:
                if check["type"] == "tables":
                    names, waited = wait_for_tables(lambda: table_names(lakehouse_id), check, table_wait, TABLE_POLL_SECONDS)
                    outcome.status, outcome.detail = evaluate_tables(names, check)
                    if waited > 0:
                        outcome.detail += (f" (the table listing was incomplete at first and completed after {waited:.0f}s)" if outcome.status == "PASS"
                                           else f" (the table listing was still incomplete after {waited:.0f}s)")
                    outcome.excerpt = f"{len(names)} tables: " + ", ".join(names)
                else:
                    main = csv_rows(lakehouse_id, check["file"])
                    joined = csv_rows(lakehouse_id, check["join"]["file"])
                    found = build_rows(main, check, joined)
                    outcome.status, outcome.detail = evaluate_rows(found, check)
                    outcome.excerpt = ", ".join(f"{label} {value}" for label, value in sorted(found.items()))
            except Exception as error:  # noqa: BLE001
                outcome.status = "FAIL"
                outcome.detail = f"{type(error).__name__}: {str(error)[:200]} (is the Fabric capacity running?)"
            outcome.seconds = round(time.monotonic() - started, 1)
    return outcomes


def work_iq_gate() -> tuple[Callable[[], str] | None, str]:
    """The Work IQ token provider, or the reason there cannot be one yet (no app, or nobody has signed in)."""
    sign_in = workiq_auth.from_settings()
    try:
        sign_in.token()
    except (lanes.SetupRequired, lanes.SignInRequired) as error:
        return None, str(error)
    return sign_in.token, ""


def judge_lane(result: lanes.LaneResult, check: dict, text: str) -> tuple[str, str]:
    """Judge a lane's answer. A lane that was never set up is skipped; one that was set up and refused, or failed, fails."""
    if result.status in (lanes.NOT_CONFIGURED, lanes.SIGN_IN_REQUIRED):
        return "SKIP", result.message
    if result.status != lanes.OK:
        return "FAIL", result.message
    return evaluate(text, check)


async def run_work_iq(checks: list[dict], token_provider: Callable[[], str] | None, skip_reason: str = "") -> list[Outcome]:
    """Ask Work IQ as the signed-in user: list its tools, then ask about the seed emails. Work IQ answers only for a user, so
    without a saved sign-in every check is skipped with the reason. A refusal (billing, licence, tenant switch) fails with the fix."""
    outcomes = [Outcome(check["id"], "Work IQ", check["name"]) for check in checks]
    if token_provider is None:
        for outcome in outcomes:
            outcome.detail = skip_reason or "Work IQ is not set up"
        return outcomes
    for check, outcome in zip(checks, outcomes):
        started = time.monotonic()
        try:
            if check["type"] == "tools":
                reply = await asyncio.to_thread(lanes.work_iq_call, await asyncio.to_thread(token_provider), "tools/list", {}, 60)
                failure = lanes.work_iq_failure(reply)
                if failure:
                    outcome.status = "SKIP" if failure[0] == lanes.SIGN_IN_REQUIRED else "FAIL"
                    outcome.detail = failure[1]
                else:
                    names = [tool.get("name", "") for tool in (lanes.parse_mcp_reply(reply.text).get("result") or {}).get("tools", [])]
                    outcome.status, outcome.detail = evaluate("\n".join(names), check)
                    outcome.excerpt = "tools: " + ", ".join(names)
            else:
                result = await lanes.run_work(check["question"], token_provider=token_provider)
                outcome.status, outcome.detail = judge_lane(result, check, result.answer)
                if outcome.status == "PASS" or result.answer:
                    outcome.excerpt = excerpt(result.answer, check.get("expectAll", []) + check.get("expectAny", []))
                if outcome.status == "FAIL" and result.status == lanes.OK and check.get("needsSeed"):
                    outcome.status, outcome.detail = "WARN", f"Work IQ answered, but {check['needsSeed']} ({outcome.detail})"
        except Exception as error:  # noqa: BLE001
            outcome.status, outcome.detail = "FAIL", f"{type(error).__name__}: {str(error)[:200]}"
        outcome.seconds = round(time.monotonic() - started, 1)
    return outcomes


async def run_web_iq(checks: list[dict]) -> list[Outcome]:
    """Call Web IQ with the configured key: every result must carry a URL, so an answer can be cited."""
    outcomes = []
    for check in checks:
        outcome = Outcome(check["id"], "Web IQ", check["name"])
        started = time.monotonic()
        try:
            result = await lanes.run_web(check["query"], {"path": check["path"], "maxResults": check.get("maxResults", 3)})
            outcome.status, outcome.detail = judge_lane(result, check, " ".join(item.title for item in result.evidence) or "-")
            if result.status == lanes.OK:
                wanted = check.get("minResults", 1)
                uncited = [item.title for item in result.evidence if not item.url]
                if len(result.evidence) < wanted:
                    outcome.status, outcome.detail = "FAIL", f"{len(result.evidence)} results, expected at least {wanted}"
                elif uncited:
                    outcome.status, outcome.detail = "FAIL", "results without a URL cannot be cited: " + ", ".join(uncited[:3])
                else:
                    outcome.status = "PASS"
                    outcome.detail = f"{len(result.evidence)} results, each with a URL"
                outcome.excerpt = "; ".join(f"{item.title} ({item.source})" for item in result.evidence[:3])
        except Exception as error:  # noqa: BLE001
            outcome.status, outcome.detail = "FAIL", f"{type(error).__name__}: {str(error)[:200]}"
        outcome.seconds = round(time.monotonic() - started, 1)
        outcomes.append(outcome)
    return outcomes


REQUIRE_AREAS = {"fabric": "Fabric IQ", "work": "Work IQ", "web": "Web IQ"}


def require_areas(outcomes: list[Outcome], area: str) -> None:
    """Turn every skipped check of an area into a failure: a check that could not run has verified nothing."""
    for outcome in outcomes:
        if outcome.area.startswith(REQUIRE_AREAS[area]) and outcome.status == "SKIP":
            outcome.status = "FAIL"
            outcome.detail = f"required (--require-{area}-iq) but not verified: {outcome.detail}"


def require_fabric_iq(outcomes: list[Outcome]) -> None:
    require_areas(outcomes, "fabric")


def print_table(outcomes: list[Outcome]) -> None:
    for o in outcomes:
        print(f"[{o.status:<4}] {o.id:<10} {o.seconds:>6.1f}s  {o.area}: {o.name}")
        if o.detail:
            print(f"         {o.detail}")
    counts = {status: sum(1 for o in outcomes if o.status == status) for status in ("PASS", "WARN", "FAIL", "SKIP")}
    print("\nSummary: " + ", ".join(f"{n} {status.lower()}" for status, n in counts.items()))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Live smoke test for the Microsoft IQ showcase deployment.")
    parser.add_argument("--env-file", required=True, help="The .env file the sample generated during provisioning.")
    parser.add_argument("--expectations", default=str(HERE / "expectations.json"), help="Questions and expected facts.")
    parser.add_argument("--only", choices=["all", "foundry", "fabric", "work", "web"], default="all", help="Limit the run to one area.")
    parser.add_argument("--timeout", type=int, default=120, help="Seconds to wait for each answer (Fabric answers take 30 to 60).")
    parser.add_argument("--table-wait", type=float, default=TABLE_WAIT_SECONDS,
                        help="Seconds to keep listing the lakehouse tables until every expected one appears. For a while after a Fabric "
                             "capacity resumes, Fabric lists only some of them. 0 lists once.")
    parser.add_argument("--kb-api-version", default=KB_API_VERSION,
                        help="Search REST api-version for the knowledge base MCP endpoint. The default is the one the pinned sample's notebooks use; "
                             "Microsoft Learn's current guidance names newer versions, so pass one if this one has been retired.")
    parser.add_argument("--json-out", help="Write the results to this JSON file.")
    parser.add_argument("--require-fabric-iq", action="store_true",
                        help="Fail, instead of skipping, every Fabric IQ check that could not run (no ontology or data agent, "
                             "or a paused capacity). Use it when the Fabric IQ items must be in place.")
    parser.add_argument("--require-work-iq", action="store_true",
                        help="Fail, instead of skipping, every Work IQ check that could not run (no Work IQ app, or nobody signed in).")
    parser.add_argument("--require-web-iq", action="store_true",
                        help="Fail, instead of skipping, every Web IQ check that could not run (no WEB_IQ_KEY).")
    args = parser.parse_args(argv)

    load_settings(Path(args.env_file))
    expectations = json.loads(Path(args.expectations).read_text(encoding="utf-8"))

    outcomes: list[Outcome] = []
    if args.only in ("all", "foundry"):
        outcomes += asyncio.run(run_foundry(expectations["foundryIq"], args.timeout, args.kb_api_version))
    if args.only in ("all", "fabric"):
        data = run_fabric_data(expectations.get("fabricData", []), args.table_wait)
        reason = CAPACITY_NOT_RUNNING if any(o.detail == CAPACITY_NOT_RUNNING for o in data) else ""
        outcomes += data
        outcomes += asyncio.run(run_fabric(expectations["fabricIq"], args.timeout, reason))
        outcomes += asyncio.run(run_fabric_agent(expectations.get("fabricAgent", []), args.timeout, reason))
    if args.only in ("all", "work"):
        provider, why = work_iq_gate()
        outcomes += asyncio.run(run_work_iq(expectations.get("workIq", []), provider, why))
    if args.only in ("all", "web"):
        outcomes += asyncio.run(run_web_iq(expectations.get("webIq", [])))
    for area in REQUIRE_AREAS:
        if getattr(args, f"require_{area}_iq"):
            require_areas(outcomes, area)

    print_table(outcomes)
    if args.json_out:
        Path(args.json_out).write_text(json.dumps([asdict(o) for o in outcomes], indent=2), encoding="utf-8")
    return 1 if any(o.status == "FAIL" for o in outcomes) else 0


if __name__ == "__main__":
    sys.exit(main())
