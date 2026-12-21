"""Live-deployment guards: pinned sources, wrapper behavior that needs no network, and the smoke test's judging logic."""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "scripts" / "live"
PWSH = shutil.which("pwsh")
needs_pwsh = pytest.mark.skipif(PWSH is None, reason="PowerShell 7 is not installed")

TENANT = "aaaaaaaa-1111-4111-8111-111111111111"
SUBSCRIPTION = "bbbbbbbb-2222-4222-8222-222222222222"


def load_smoke():
    spec = importlib.util.spec_from_file_location("smoke_test", LIVE / "smoke_test.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def plan(tmp_path, deployment=None, tenant=TENANT, flags=()):
    ids = {"tenant": {"tenantId": tenant, "subscriptionId": SUBSCRIPTION}}
    if deployment is not None:
        ids["deployment"] = deployment
    path = tmp_path / "ids.json"
    path.write_text(json.dumps(ids), encoding="utf-8")
    return subprocess.run(
        [PWSH, "-NoProfile", "-File", str(LIVE / "live-demo.ps1"), "-Action", "Plan", "-IdsFile", str(path), *flags],
        capture_output=True, text=True, timeout=120,
    )


# --- pinned sources ---------------------------------------------------------------------------

def test_lock_pins_full_commits_of_public_microsoft_repositories():
    lock = json.loads((LIVE / "upstream.lock.json").read_text(encoding="utf-8"))
    assert set(lock["sources"]) == {"iqdeepdive", "iq-series"}
    for name, source in lock["sources"].items():
        assert re.fullmatch(r"[0-9a-f]{40}", source["commit"]), f"{name} must be pinned to a full commit SHA"
        assert re.fullmatch(r"https://github\.com/microsoft/[\w.-]+\.git", source["url"])


# --- wrapper behavior that needs no network ---------------------------------------------------

@needs_pwsh
def test_wrapper_parses_cleanly():
    script = (
        "$e=$null;$t=$null;"
        f"[void][System.Management.Automation.Language.Parser]::ParseFile('{LIVE / 'live-demo.ps1'}',[ref]$t,[ref]$e);"
        "$e | ForEach-Object { $_.Message }; exit $e.Count"
    )
    result = subprocess.run([PWSH, "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stdout


@needs_pwsh
def test_plan_masks_identifiers_unless_asked(tmp_path):
    masked = plan(tmp_path)
    assert masked.returncode == 0, masked.stderr
    assert TENANT not in masked.stdout and SUBSCRIPTION not in masked.stdout
    assert "aaaaaaaa-****" in masked.stdout and "bbbbbbbb-****" in masked.stdout
    revealed = plan(tmp_path, flags=("-ShowIds",))
    assert TENANT in revealed.stdout and SUBSCRIPTION in revealed.stdout


@needs_pwsh
def test_plan_uses_documented_defaults(tmp_path):
    out = plan(tmp_path).stdout
    assert re.search(r"AZURE_AI_SEARCH_SKU_NAME\s+basic", out)
    assert re.search(r"AZURE_LOCATION\s+swedencentral", out)
    assert re.search(r"AZURE_RESOURCE_GROUP\s+rg-iq-showcase", out)
    assert re.search(r"ENABLE_FABRIC_CAPACITY\s+true", out), "the default creates a Fabric capacity"


@needs_pwsh
def test_plan_existing_capacity_reuses_it_instead_of_creating_one(tmp_path):
    out = plan(tmp_path, {"fabric": "existing", "fabricCapacityName": "cap1", "fabricCapacityResourceGroup": "rg1"}).stdout
    assert re.search(r"ENABLE_FABRIC_CAPACITY\s+false", out)
    assert re.search(r"ENABLE_FABRIC_ITEMS\s+true", out)
    assert "FABRIC_WORKSPACE_ID" in out and "cap1" in out
    assert "FABRIC_CAPACITY_ID" not in out, "the template overwrites FABRIC_CAPACITY_ID, so the script must not rely on it"


@needs_pwsh
def test_plan_without_fabric_sets_no_fabric_values(tmp_path):
    out = plan(tmp_path, {"fabric": "create"}, flags=("-SkipFabric",)).stdout
    assert re.search(r"ENABLE_FABRIC_ITEMS\s+false", out) and re.search(r"ENABLE_FABRIC_CAPACITY\s+false", out)
    assert "FABRIC_TENANT_ID" not in out and "FABRIC_ADMIN_UPN" not in out


@needs_pwsh
@pytest.mark.parametrize(
    "deployment, tenant, message",
    [
        (None, "<TENANT_ID>", "must be a GUID"),
        ({"environmentName": "Bad_Name"}, TENANT, "environmentName"),
        ({"searchSku": "free"}, TENANT, "Search SKU"),
        ({"fabric": "existing"}, TENANT, "fabricCapacityName"),
    ],
)
def test_plan_rejects_invalid_configuration(tmp_path, deployment, tenant, message):
    result = plan(tmp_path, deployment, tenant=tenant)
    assert result.returncode != 0
    assert message in result.stdout + result.stderr


# --- reading the sample's post-provision output -----------------------------------------------

TOOLBOX_NOT_FOUND = """\
Created toolbox 'hr-agent-tools' version 6.
Traceback (most recent call last):
  File "C:\\sample\\infra\\create-toolbox-foundryiq.py", line 97, in <module>
    create_or_update_toolbox(
    ~~~~~~~~~~~~~~~~~~~~~~~~^
  File "C:\\sample\\.venv\\Lib\\site-packages\\azure\\core\\exceptions.py", line 163, in map_error
    raise error
azure.core.exceptions.ResourceNotFoundError: (NotFound) Project not found
Code: NotFound
Message: Project not found
Creating the optional Fabric lakehouse and ontology...
"""
GRAPH_FAILURE = """\
Traceback (most recent call last):
  File "C:\\sample\\infra\\create-fabric-graph.py", line 210, in <module>
    main()
RuntimeError: Graph refresh did not complete
"""
SDK_KEY_ERROR = """\
Traceback (most recent call last):
  File "C:\\sample\\infra\\create-lakehouse.py", line 880, in main
    lakehouse = create_or_get_lakehouse(workspace_id, name)
KeyError: 'status'
"""
ONTOLOGY_BLOCKED = """\
[18:28:17] ERROR: HttpResponseError: (None) The feature is not available
[18:28:17] Traceback:
Traceback (most recent call last):
  File "C:\\sample\\infra\\create-lakehouse.py", line 1062, in main
    ontology = create_or_get_ontology(workspace_id, name)
azure.core.exceptions.HttpResponseError: (None) The feature is not available
Code: None
Message: The feature is not available

Creating the Fabric data agent...
Traceback (most recent call last):
  File "C:\\sample\\infra\\create-fabric-data-agent.py", line 543, in <module>
    main()
RuntimeError: FABRIC_ONTOLOGY_ID is required to create the Fabric data agent.
Postprovision setup complete.
"""
MISSING = "FABRIC_ONTOLOGY_ID", "FABRIC_DATA_AGENT_ID"


def verdict(tmp_path, log, missing=(), previous=""):
    """Run the wrapper's own Get-PassVerdict, extracted from the script, in strict mode."""
    log_path = tmp_path / "hook.log"
    log_path.write_text(log, encoding="utf-8")
    names = ", ".join(f"'{m}'" for m in missing)
    script = (
        "Set-StrictMode -Version Latest;$e=$null;$t=$null;"
        f"$ast=[System.Management.Automation.Language.Parser]::ParseFile('{LIVE / 'live-demo.ps1'}',[ref]$t,[ref]$e);"
        "$defs=($ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] "
        "-and $n.Name -in 'Get-FailedHookScript','Get-PassVerdict'},$true) | ForEach-Object { $_.Extent.Text }) -join [Environment]::NewLine;"
        "Invoke-Expression $defs;"
        f"$lines=[System.IO.File]::ReadAllLines('{log_path}');"
        f"Get-PassVerdict $lines @({names}) '{previous}' | ConvertTo-Json -Compress"
    )
    result = subprocess.run([PWSH, "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@needs_pwsh
def test_a_clean_pass_is_done(tmp_path):
    out = verdict(tmp_path, "Postprovision setup complete.\n")
    assert out["Done"] is True and out["Reason"] == "" and out["Retry"] == [] and out["Blocked"] == []


@needs_pwsh
def test_a_failed_step_is_retried_even_when_every_fabric_identifier_exists(tmp_path):
    out = verdict(tmp_path, GRAPH_FAILURE)
    assert out["Done"] is False
    assert out["Retry"] == ["create-fabric-graph.py"]


@needs_pwsh
def test_a_toolbox_update_that_foundry_rejects_is_reported_but_not_retried(tmp_path):
    out = verdict(tmp_path, TOOLBOX_NOT_FOUND)
    assert out["Done"] is True and out["Retry"] == []
    assert out["Blocked"] == ["create-toolbox-foundryiq.py"]


@needs_pwsh
def test_the_ontology_tenant_setting_is_final_and_the_data_agent_failure_that_follows_is_too(tmp_path):
    out = verdict(tmp_path, ONTOLOGY_BLOCKED, MISSING)
    assert out["Done"] is True and out["Reason"] == "FeatureNotAvailable" and out["Retry"] == [] and out["Blocked"] == []


@needs_pwsh
def test_a_retriable_failure_is_not_hidden_by_the_final_ontology_error_printed_right_after_it(tmp_path):
    # The ontology message is printed before its own traceback, so it sits directly after the key error.
    out = verdict(tmp_path, SDK_KEY_ERROR + ONTOLOGY_BLOCKED, MISSING)
    assert out["Done"] is False and out["Retry"] == ["create-lakehouse.py"]


@needs_pwsh
def test_a_repeat_with_no_progress_stops(tmp_path):
    first = verdict(tmp_path, GRAPH_FAILURE, MISSING)
    assert first["Done"] is False and first["Retry"] == ["create-fabric-graph.py"]
    again = verdict(tmp_path, GRAPH_FAILURE, MISSING, previous=first["Signature"])
    assert again["Done"] is True and again["Reason"] == "NoProgress"


def provision(tmp_path, *passes):
    """Run the wrapper's own Invoke-Provision with a stubbed azd that prints one canned output per pass."""
    for number, text in enumerate(passes, start=1):
        (tmp_path / f"pass{number}.log").write_text(text, encoding="utf-8")
    script = (
        "Set-StrictMode -Version Latest;$e=$null;$t=$null;"
        f"$ast=[System.Management.Automation.Language.Parser]::ParseFile('{LIVE / 'live-demo.ps1'}',[ref]$t,[ref]$e);"
        "$defs=($ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] "
        "-and $n.Name -in 'Get-FailedHookScript','Get-PassVerdict','Invoke-Provision'},$true) | ForEach-Object { $_.Extent.Text }) -join [Environment]::NewLine;"
        "Invoke-Expression $defs;"
        f"$DeepDive='{tmp_path}';$Cfg=[pscustomobject]@{{EnvName='x'}};$script:calls=0;$script:dir='{tmp_path}';"
        "function Resolve-PythonRequest { 'cpython-3.13' }; function Write-Note([string]$Text) { };"
        "function Get-MissingFabricSettings { @('FABRIC_ONTOLOGY_ID') };"
        "function azd { $script:calls++; $n=[Math]::Min($script:calls,@(Get-ChildItem $script:dir -Filter 'pass*.log').Count);"
        "Get-Content (Join-Path $script:dir \"pass$n.log\"); $global:LASTEXITCODE=0 };"
        "$r=Invoke-Provision 6>$null | Select-Object -Last 1;"
        "[pscustomobject]@{Calls=$script:calls;Reason=$r.Reason;Failed=@($r.Failed);Blocked=@($r.Blocked);Missing=@($r.Missing)} | ConvertTo-Json -Compress"
    )
    result = subprocess.run([PWSH, "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout.strip().splitlines()[-1])


@needs_pwsh
def test_provisioning_runs_another_pass_for_a_failed_step_and_then_accepts_the_blocked_ontology(tmp_path):
    out = provision(tmp_path, GRAPH_FAILURE + ONTOLOGY_BLOCKED, ONTOLOGY_BLOCKED)
    assert out["Calls"] == 2, "the graph failure must trigger a second pass even though the ontology error is final"
    assert out["Reason"] == "FeatureNotAvailable" and out["Failed"] == []


@needs_pwsh
def test_provisioning_gives_up_and_names_a_step_that_keeps_failing(tmp_path):
    out = provision(tmp_path, GRAPH_FAILURE + ONTOLOGY_BLOCKED, GRAPH_FAILURE + ONTOLOGY_BLOCKED)
    assert out["Calls"] == 2 and out["Reason"] == "NoProgress"
    assert out["Failed"] == ["create-fabric-graph.py"]


@needs_pwsh
def test_provisioning_stops_after_one_pass_when_only_the_ontology_setting_is_missing(tmp_path):
    out = provision(tmp_path, ONTOLOGY_BLOCKED)
    assert out["Calls"] == 1 and out["Reason"] == "FeatureNotAvailable" and out["Failed"] == [] and out["Blocked"] == []


@needs_pwsh
def test_provisioning_does_not_spend_a_pass_on_a_toolbox_update_that_foundry_rejects(tmp_path):
    out = provision(tmp_path, TOOLBOX_NOT_FOUND + ONTOLOGY_BLOCKED)
    assert out["Calls"] == 1 and out["Reason"] == "FeatureNotAvailable"
    assert out["Blocked"] == ["create-toolbox-foundryiq.py"] and out["Failed"] == []


# --- smoke test judging logic -----------------------------------------------------------------

def expectations():
    data = json.loads((LIVE / "expectations.json").read_text(encoding="utf-8"))
    return {check["id"]: check for check in data["foundryIq"] + data["fabricIq"] + data["fabricData"]}


def test_expectations_are_well_formed():
    data = json.loads((LIVE / "expectations.json").read_text(encoding="utf-8"))
    checks = data["foundryIq"] + data["fabricIq"] + data["fabricData"]
    assert len({c["id"] for c in checks}) == len(checks), "check ids must be unique"
    for check in checks:
        assert {"id", "name", "type"} <= set(check)
        assert any(key in check for key in ("expectAll", "expectAny", "expectRegex", "expectRows")), check["id"]
        if check["type"] == "tool":
            assert check["tool"]
        if check["type"] == "retrieve":
            assert check["queries"] and check["knowledgeBase"]
        if check["type"] == "rows":
            assert check["file"] and check["lakehouse"] and {"file", "on", "label"} <= set(check["join"])
        if check["type"] == "tables":
            assert check["lakehouse"] and check["expectAll"]


def test_live_expectations_match_the_click_through_story():
    story = (ROOT / "samples" / "click-through" / "scenario.js").read_text(encoding="utf-8")
    live = (LIVE / "expectations.json").read_text(encoding="utf-8")
    for fact in ("Seattle", "Tacoma", "106", "Olympic Outdoor Goods", "Harbor Home Products", "Chief Operating Officer"):
        assert fact in live, f"expectations.json lost the fact {fact!r}"
        assert fact in story, f"the click-through story no longer mentions {fact!r}, which the live checks assert"


def test_stock_check_passes_on_available_quantities_and_fails_on_on_hand_quantities():
    smoke, check = load_smoke(), expectations()["FABRIC-2"]
    available = "Seattle: 30, Tacoma: 106, Everett: 72, Spokane: 48, Online: 78."
    on_hand = "Seattle: 41, Tacoma: 106, Everett: 79, Spokane: 60, Online: 82."
    assert smoke.evaluate(available, check)[0] == "PASS"
    status, detail = smoke.evaluate(on_hand, check)
    assert status == "FAIL" and "30" in detail and "72" in detail


STORES = [{"store_id": f"STORE-{c[:3].upper()}", "city": c} for c in ("Seattle", "Bellevue", "Tacoma", "Everett", "Spokane", "Online")]
SUPPLIERS = [{"supplier_id": "SUP-005", "supplier_name": "Olympic Outdoor Goods", "lead_time_days": "12"},
             {"supplier_id": "SUP-010", "supplier_name": "Harbor Home Products", "lead_time_days": "3"}]


def inventory_rows(**available):
    return [{"store_id": f"STORE-{city[:3].upper()}", "sku": "HTHM001600", "available_quantity": str(qty)} for city, qty in available.items()]


def test_lakehouse_stock_check_joins_store_names_and_compares_exact_numbers():
    smoke, check = load_smoke(), expectations()["FABRIC-LH-2"]
    good = inventory_rows(Seattle=30, Tacoma=106, Everett=72, Spokane=48, Online=78)
    other_sku = [{"store_id": "STORE-BEL", "sku": "OTHER", "available_quantity": "9"}]
    found = smoke.build_rows(good + other_sku, check, STORES)
    assert found == {"Seattle": "30", "Tacoma": "106", "Everett": "72", "Spokane": "48", "Online": "78"}
    assert smoke.evaluate_rows(found, check)[0] == "PASS"


def test_lakehouse_stock_check_fails_on_a_wrong_number_or_a_store_that_should_have_no_row():
    smoke, check = load_smoke(), expectations()["FABRIC-LH-2"]
    wrong = smoke.build_rows(inventory_rows(Seattle=41, Tacoma=106, Everett=72, Spokane=48, Online=78), check, STORES)
    status, detail = smoke.evaluate_rows(wrong, check)
    assert status == "FAIL" and "Seattle: expected 30, found 41" in detail
    stocked = smoke.build_rows(inventory_rows(Seattle=30, Tacoma=106, Everett=72, Spokane=48, Online=78, Bellevue=5), check, STORES)
    status, detail = smoke.evaluate_rows(stocked, check)
    assert status == "FAIL" and "Bellevue" in detail


def test_lakehouse_supplier_check_takes_lead_times_from_the_joined_table():
    smoke, check = load_smoke(), expectations()["FABRIC-LH-3"]
    links = [{"supplier_id": "SUP-005", "sku": "HTHM001600"}, {"supplier_id": "SUP-010", "sku": "HTHM001600"}, {"supplier_id": "SUP-001", "sku": "OTHER"}]
    found = smoke.build_rows(links, check, SUPPLIERS)
    assert found == {"Olympic Outdoor Goods": "12", "Harbor Home Products": "3"}
    assert smoke.evaluate_rows(found, check)[0] == "PASS"
    assert smoke.evaluate_rows({"Olympic Outdoor Goods": "12"}, check)[0] == "FAIL"


def test_not_stocked_check_distinguishes_no_from_yes():
    smoke, check = load_smoke(), expectations()["FABRIC-3"]
    assert smoke.evaluate("No. The Bellevue store does not carry this hammer.", check)[0] == "PASS"
    assert smoke.evaluate("Yes, Bellevue carries it with 25 units available.", check)[0] == "FAIL"


def test_supplier_check_needs_both_suppliers_and_their_lead_times():
    smoke, check = load_smoke(), expectations()["FABRIC-4"]
    good = "Olympic Outdoor Goods (12 days) and Harbor Home Products (3 days)."
    assert smoke.evaluate(good, check)[0] == "PASS"
    status, detail = smoke.evaluate("Olympic Outdoor Goods (12 days).", check)
    assert status == "FAIL" and "Harbor Home Products" in detail


def test_empty_responses_fail():
    smoke = load_smoke()
    assert smoke.evaluate("  \n ", expectations()["FOUNDRY-2"]) == ("FAIL", "the response was empty")


def test_retrieve_arguments_follow_the_advertised_schema():
    smoke = load_smoke()
    queries = ["first", "second"]
    assert smoke.retrieve_arguments(SimpleNamespace(inputSchema={"properties": {"queries": {}}}), queries) == {"queries": queries}
    assert smoke.retrieve_arguments(SimpleNamespace(inputSchema={"properties": {"query": {}}}), queries) == {"query": "first"}
    assert smoke.retrieve_arguments(SimpleNamespace(inputSchema={}), queries) == {"queries": queries}


def test_excerpt_centres_on_the_first_needle_found():
    smoke = load_smoke()
    text = "x " * 200 + "the Chief Operating Officer owns inventory strategy " + "y " * 200
    snippet = smoke.excerpt(text, ["missing", "Chief Operating Officer"], width=80)
    assert "Chief Operating Officer" in snippet and snippet.startswith("...") and len(snippet) < 100


# --- the lakehouse table listing right after a Fabric capacity resumes --------------------------

FULL_LISTING = ["products", "categories", "stores", "inventory", "suppliers", "product_suppliers", "reviewers", "reviews",
                "features", "review_feature_mentions", "year_weights"]


class Clock:
    """A fake clock: sleeping moves time forward, so the waits in these tests take no real time."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class Listings:
    """One table listing per call, the last one repeated: a lakehouse catalog that is still loading."""

    def __init__(self, *answers, clock=None, takes=0):
        self.answers, self.calls, self.clock, self.takes = answers, 0, clock, takes

    def __call__(self):
        answer = self.answers[min(self.calls, len(self.answers) - 1)]
        self.calls += 1
        if self.clock:
            self.clock.sleep(self.takes)
        return list(answer)


class ScriptedClient:
    """Enough of httpx.Client for run_fabric_data: a context manager with a scripted get()."""

    def __init__(self, get):
        self.get = get

    def __enter__(self):
        return self

    def __exit__(self, *error):
        return False


def script_fabric(monkeypatch, smoke, listings, lakehouses=None):
    """Point run_fabric_data at a scripted Fabric: one lakehouse (or the given answer) and a table listing that fills in over several calls."""
    def get(url, headers=None):
        if url.endswith("/lakehouses"):
            if lakehouses is not None:
                return lakehouses
            payload = {"value": [{"displayName": "ContosoDIYLakehouse", "id": "lakehouse-1"}]}
        elif url.endswith("/tables"):
            payload = {"data": [{"name": name} for name in listings()]}
        else:
            raise AssertionError(f"unexpected request: {url}")
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: payload)

    monkeypatch.setitem(sys.modules, "httpx", SimpleNamespace(Client=lambda **options: ScriptedClient(get)))
    monkeypatch.setattr(smoke, "azd_token", lambda scope: "token")
    monkeypatch.setattr(smoke, "setting", lambda name, default="": "workspace-1")
    monkeypatch.setattr(smoke, "TABLE_POLL_SECONDS", 0)


def fabric_error(status, code):
    """A Fabric error answer: its JSON body carries the error code, and raise_for_status() raises as httpx does for a 4xx."""
    def raise_for_status():
        raise RuntimeError(f"Client error '{status}'")

    return SimpleNamespace(json=lambda: {"errorCode": code, "message": "scripted"}, raise_for_status=raise_for_status)


def test_the_table_listing_is_awaited_until_every_expected_table_appears():
    smoke, check, clock = load_smoke(), expectations()["FABRIC-LH-1"], Clock()
    listings = Listings(["products", "inventory"], FULL_LISTING[:5], FULL_LISTING)
    names, waited = smoke.wait_for_tables(listings, check, wait=60, interval=5, sleep=clock.sleep, clock=clock)
    assert names == FULL_LISTING and listings.calls == 3 and waited == 10
    assert smoke.evaluate_tables(names, check)[0] == "PASS"


def test_tables_that_stay_missing_still_fail_once_the_wait_is_over():
    smoke, check, clock = load_smoke(), expectations()["FABRIC-LH-1"], Clock()
    listings = Listings(["products", "inventory", "suppliers", "product_suppliers"])
    names, waited = smoke.wait_for_tables(listings, check, wait=30, interval=10, sleep=clock.sleep, clock=clock)
    status, detail = smoke.evaluate_tables(names, check)
    assert status == "FAIL" and "stores" in detail
    assert listings.calls == 4 and waited == 30


def test_a_table_counts_only_under_its_own_name():
    smoke, check = load_smoke(), expectations()["FABRIC-LH-1"]
    assert smoke.evaluate_tables(["products", "stores", "inventory", "product_suppliers"], check) == ("FAIL", "missing: suppliers")
    assert smoke.evaluate_tables(["Products", "STORES", "inventory", "Suppliers", "product_suppliers"], check)[0] == "PASS"
    assert smoke.evaluate_tables([], check) == ("FAIL", "the lakehouse lists no tables")


def test_the_wait_does_not_end_on_a_name_that_only_contains_a_missing_table():
    smoke, check, clock = load_smoke(), expectations()["FABRIC-LH-1"], Clock()
    listings = Listings(["products", "stores", "inventory", "product_suppliers"], FULL_LISTING)
    names, waited = smoke.wait_for_tables(listings, check, wait=60, interval=5, sleep=clock.sleep, clock=clock)
    assert names == FULL_LISTING and listings.calls == 2 and waited == 5


def test_a_wait_of_zero_lists_the_tables_once():
    smoke, check, clock = load_smoke(), expectations()["FABRIC-LH-1"], Clock()
    listings = Listings(["products"], FULL_LISTING)
    names, waited = smoke.wait_for_tables(listings, check, wait=0, interval=5, sleep=clock.sleep, clock=clock)
    assert names == ["products"] and listings.calls == 1 and waited == 0


def test_a_slow_but_complete_first_listing_is_not_counted_as_waiting():
    smoke, check, clock = load_smoke(), expectations()["FABRIC-LH-1"], Clock()
    listings = Listings(FULL_LISTING, clock=clock, takes=2)
    names, waited = smoke.wait_for_tables(listings, check, wait=60, interval=5, sleep=clock.sleep, clock=clock)
    assert names == FULL_LISTING and listings.calls == 1 and waited == 0 and clock.now == 2


def test_the_lakehouse_check_waits_for_the_listing_instead_of_failing_on_the_first_answer(monkeypatch):
    smoke, check = load_smoke(), expectations()["FABRIC-LH-1"]
    listings = Listings(["products", "inventory"], FULL_LISTING)
    script_fabric(monkeypatch, smoke, listings)
    (outcome,) = smoke.run_fabric_data([check], table_wait=30)
    assert outcome.status == "PASS" and listings.calls == 2 and outcome.excerpt.startswith("11 tables")

    listings = Listings(["products", "inventory"], FULL_LISTING)
    script_fabric(monkeypatch, smoke, listings)
    (outcome,) = smoke.run_fabric_data([check], table_wait=0)
    assert outcome.status == "FAIL" and "stores" in outcome.detail and listings.calls == 1


def test_the_table_wait_option_reaches_the_lakehouse_check(monkeypatch, tmp_path):
    smoke, seen = load_smoke(), []

    async def no_ontology_checks(checks, timeout, skip_reason=""):
        return []

    monkeypatch.setattr(smoke, "load_settings", lambda env_file: None)
    monkeypatch.setattr(smoke, "run_fabric_data", lambda checks, table_wait: seen.append(table_wait) or [])
    monkeypatch.setattr(smoke, "run_fabric", no_ontology_checks)
    assert smoke.main(["--env-file", str(tmp_path / ".env"), "--only", "fabric", "--table-wait", "7"]) == 0
    assert seen == [7]


# --- a paused Fabric capacity ------------------------------------------------------------------

def test_a_paused_capacity_skips_the_lakehouse_checks_instead_of_failing(monkeypatch):
    smoke = load_smoke()
    checks = [expectations()[check_id] for check_id in ("FABRIC-LH-1", "FABRIC-LH-2", "FABRIC-LH-3")]
    listings = Listings(FULL_LISTING)
    script_fabric(monkeypatch, smoke, listings, lakehouses=fabric_error(404, "CapacityNotActive"))
    outcomes = smoke.run_fabric_data(checks)
    assert [o.status for o in outcomes] == ["SKIP"] * 3
    assert {o.detail for o in outcomes} == {smoke.CAPACITY_NOT_RUNNING} and listings.calls == 0

    script_fabric(monkeypatch, smoke, listings, lakehouses=fabric_error(404, "WorkspaceNotFound"))
    outcomes = smoke.run_fabric_data(checks)
    assert [o.status for o in outcomes] == ["FAIL"] * 3 and "could not list lakehouses" in outcomes[0].detail


def test_the_ontology_checks_are_skipped_too_when_the_capacity_is_paused(monkeypatch, tmp_path):
    smoke, report = load_smoke(), tmp_path / "report.json"
    paused = [smoke.Outcome("FABRIC-LH-1", "Fabric IQ data", "Lakehouse tables", "SKIP", smoke.CAPACITY_NOT_RUNNING)]
    monkeypatch.setattr(smoke, "load_settings", lambda env_file: None)
    monkeypatch.setattr(smoke, "setting", lambda name, default="": "https://fabric.example/mcp" if name == "FABRIC_ONTOLOGY_MCP_URL" else default)
    monkeypatch.setattr(smoke, "run_fabric_data", lambda checks, table_wait: paused)
    assert smoke.main(["--env-file", str(tmp_path / ".env"), "--only", "fabric", "--json-out", str(report)]) == 0
    rows = {row["id"]: row for row in json.loads(report.read_text(encoding="utf-8"))}
    assert {rows[name]["status"] for name in ("FABRIC-1", "FABRIC-2", "FABRIC-3", "FABRIC-4")} == {"SKIP"}
    assert rows["FABRIC-2"]["detail"] == smoke.CAPACITY_NOT_RUNNING and "FABRIC-0" not in rows
