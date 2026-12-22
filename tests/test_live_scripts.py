"""Live-deployment guards: pinned sources, wrapper behavior that needs no network, and the smoke test's judging logic."""
import asyncio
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
    if str(LIVE) not in sys.path:
        sys.path.insert(0, str(LIVE))  # smoke_test imports its sibling helper module the way it does when run as a script
    spec = importlib.util.spec_from_file_location("smoke_test", LIVE / "smoke_test.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(autouse=True)
def no_ambient_fabric_endpoints(monkeypatch):
    """The smoke test falls back to the process environment, so a developer's own endpoints must not reach these tests."""
    for name in ("FABRIC_ONTOLOGY_MCP_URL", "FABRIC_DATA_AGENT_MCP_URL"):
        monkeypatch.delenv(name, raising=False)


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
TOOLBOX_SUBDOMAIN = TOOLBOX_NOT_FOUND.replace(
    "(NotFound) Project not found\nCode: NotFound\nMessage: Project not found",
    "(ResourceNotFound) Subdomain does not map to a resource.\nCode: ResourceNotFound\nMessage: Subdomain does not map to a resource.",
)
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
@pytest.mark.parametrize("log", [TOOLBOX_NOT_FOUND, TOOLBOX_SUBDOMAIN], ids=["project-not-found", "subdomain-not-mapped"])
def test_a_toolbox_step_that_foundry_rejects_gets_another_pass_and_is_reported_as_blocked(tmp_path, log):
    assert ("Subdomain does not map to a resource" in log) == (log is TOOLBOX_SUBDOMAIN)
    out = verdict(tmp_path, log)
    assert out["Done"] is False and out["Retry"] == ["create-toolbox-foundryiq.py"]
    assert out["Blocked"] == ["create-toolbox-foundryiq.py"]
    again = verdict(tmp_path, log, previous=out["Signature"])
    assert again["Done"] is True and again["Reason"] == "NoProgress"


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


def provision(tmp_path, *passes, missing=("FABRIC_ONTOLOGY_ID",)):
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
        f"function Get-MissingFabricSettings {{ @({', '.join(repr(name) for name in missing)}) }};"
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
@pytest.mark.parametrize("toolbox_log", [TOOLBOX_NOT_FOUND, TOOLBOX_SUBDOMAIN], ids=["project-not-found", "subdomain-not-mapped"])
def test_provisioning_stops_at_the_tenant_setting_even_when_the_toolbox_failed_too(tmp_path, toolbox_log):
    out = provision(tmp_path, toolbox_log + ONTOLOGY_BLOCKED)
    assert out["Calls"] == 1 and out["Reason"] == "FeatureNotAvailable"
    assert out["Blocked"] == ["create-toolbox-foundryiq.py"] and out["Failed"] == []


@needs_pwsh
def test_a_toolbox_that_foundry_accepts_on_the_next_pass_ends_the_deployment_cleanly(tmp_path):
    out = provision(tmp_path, TOOLBOX_SUBDOMAIN, "Postprovision setup complete.\n", missing=())
    assert out["Calls"] == 2 and out["Reason"] == "" and out["Failed"] == [] and out["Blocked"] == [] and out["Missing"] == []


@needs_pwsh
def test_a_toolbox_that_keeps_failing_costs_one_extra_pass_and_is_reported_once(tmp_path):
    out = provision(tmp_path, TOOLBOX_NOT_FOUND, TOOLBOX_NOT_FOUND, missing=())
    assert out["Calls"] == 2 and out["Reason"] == "NoProgress"
    assert out["Blocked"] == ["create-toolbox-foundryiq.py"] and out["Failed"] == []


# --- Fabric IQ safeguards in the wrapper --------------------------------------------------------

def run_wrapper_functions(tmp_path, names, body):
    """Run PowerShell against functions extracted from live-demo.ps1, which cannot be dot-sourced because it runs an action."""
    listed = ", ".join(f"'{name}'" for name in names)
    harness = tmp_path / "harness.ps1"
    harness.write_text(
        "Set-StrictMode -Version Latest\n"
        "$e = $null; $t = $null\n"
        f"$ast = [System.Management.Automation.Language.Parser]::ParseFile('{LIVE / 'live-demo.ps1'}', [ref]$t, [ref]$e)\n"
        "$defs = ($ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] "
        f"-and $n.Name -in {listed} }}, $true) | ForEach-Object {{ $_.Extent.Text }}) -join [Environment]::NewLine\n"
        "Invoke-Expression $defs\n"
        "$FabricBase = 'https://fabric.example/v1'; $FabricScope = 'scope'; $ShowIds = $true\n"
        "$script:calls = [System.Collections.Generic.List[string]]::new()\n"
        "$script:names = [System.Collections.Generic.List[string]]::new()\n"
        "function Start-Sleep { }\n"
        "function Invoke-Api { param([string]$Uri, [string]$Scope, [string]$Method = 'GET', $Body = $null)\n"
        "    $script:calls.Add(\"$Method $Uri\"); if ($Body) { $script:names.Add([string]$Body.displayName) }; & $script:answer $Uri $Method }\n" + body,
        encoding="utf-8",
    )
    result = subprocess.run([PWSH, "-NoProfile", "-File", str(harness)], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout.strip().splitlines()[-1])


def fabric_answer(status, body="$null"):
    return f"[pscustomobject]@{{ Status = {status}; Body = {body} }}"


def fabric_failure(status, code):
    return fabric_answer(status, f"[pscustomobject]@{{ errorCode = '{code}'; message = 'scripted' }}")


# What Fabric answers to a create request for an item type, by the state the probe should report.
CREATE_ANSWERS = {
    "available": "if ($Method -eq 'POST') { " + fabric_answer(201, "[pscustomobject]@{ id = 'item-1' }") + " } else { " + fabric_answer(200) + " }",
    "blocked": fabric_failure(403, "FeatureNotAvailable"),
    "paused": fabric_failure(404, "CapacityNotActive"),
    "unknown": fabric_failure(500, "InternalError"),
}
ACCEPTED_ANSWER = (
    "switch ($Method) { 'POST' { " + fabric_answer(202) + " } 'GET' { "
    + fabric_answer(200, "[pscustomobject]@{ value = @([pscustomobject]@{ displayName = 'probe-item'; id = 'item-2' }) }")
    + " } default { " + fabric_answer(200) + " } }"
)


@needs_pwsh
@pytest.mark.parametrize(
    "answer, state, deleted",
    [
        (CREATE_ANSWERS["available"], "available", "item-1"),
        (ACCEPTED_ANSWER, "available", "item-2"),
        (CREATE_ANSWERS["blocked"], "blocked", None),
        (CREATE_ANSWERS["paused"], "paused", None),
        (CREATE_ANSWERS["unknown"], "unknown", None),
    ],
    ids=["created", "accepted-then-listed", "feature-not-available", "capacity-paused", "other-error"],
)
def test_the_probe_reports_what_fabric_answers_and_deletes_only_what_it_created(tmp_path, answer, state, deleted):
    out = run_wrapper_functions(tmp_path, ["Test-FabricItemType", "Get-FabricErrorMessage", "Get-ErrorText"], f"""
$script:answer = {{ param($Uri, $Method) {answer} }}
$r = Test-FabricItemType 'ws-1' 'ontologies' 'probe-item'
[pscustomobject]@{{ State = $r.State; Calls = @($script:calls) }} | ConvertTo-Json -Compress
""")
    assert out["State"] == state
    assert out["Calls"][0] == "POST https://fabric.example/v1/workspaces/ws-1/ontologies"
    removed = [call for call in out["Calls"] if call.startswith("DELETE")]
    assert removed == ([f"DELETE https://fabric.example/v1/workspaces/ws-1/ontologies/{deleted}"] if deleted else [])


def probe_fabric_iq(tmp_path, ontology, agent, strict, blocked_status):
    return run_wrapper_functions(
        tmp_path,
        ["Test-FabricItemType", "Test-FabricIq", "Assert-FabricIqAvailable", "Get-FabricIqFix", "Get-FabricErrorMessage", "Get-ErrorText", "Add-Result", "Hide-Id"],
        f"""
$RequireFabricIQ = ${str(strict).lower()}
$script:Results = [System.Collections.Generic.List[object]]::new()
$script:answer = {{ param($Uri, $Method) if ($Uri -like '*/ontologies*') {{ {CREATE_ANSWERS[ontology]} }} else {{ {CREATE_ANSWERS[agent]} }} }}
$iq = Test-FabricIq 'ws-1' '{blocked_status}'
$stopped = ''
try {{ Assert-FabricIqAvailable $iq }} catch {{ $stopped = $_.Exception.Message }}
[pscustomobject]@{{ Rows = @($script:Results | ForEach-Object {{ "$($_.Check)=$($_.Status)" }}); Stopped = $stopped; Names = @($script:names) }} | ConvertTo-Json -Compress
""",
    )


@needs_pwsh
def test_the_probe_item_names_use_only_letters_and_digits_because_the_ontology_rejects_a_hyphen(tmp_path):
    out = probe_fabric_iq(tmp_path, "available", "available", strict=False, blocked_status="WARN")
    assert len(out["Names"]) == 2
    assert all(re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", name) for name in out["Names"]), out["Names"]


@needs_pwsh
def test_an_unexpected_answer_is_reported_with_the_sentence_fabric_gave_and_not_the_whole_body(tmp_path):
    invalid = fabric_answer(400, "[pscustomobject]@{ errorCode = 'InvalidInput'; message = 'The request has an invalid input'; requestId = 'abc'; "
                                 "moreDetails = @([pscustomobject]@{ errorCode = 'InvalidParameter'; message = 'DisplayName is Invalid for ArtifactType.' }) }")
    out = run_wrapper_functions(tmp_path, ["Test-FabricItemType", "Get-FabricErrorMessage", "Get-ErrorText"], f"""
$script:answer = {{ param($Uri, $Method) {invalid} }}
$r = Test-FabricItemType 'ws-1' 'ontologies' 'probe-item'
[pscustomobject]@{{ State = $r.State; Detail = $r.Detail }} | ConvertTo-Json -Compress
""")
    assert out == {"State": "unknown", "Detail": "HTTP 400 InvalidInput DisplayName is Invalid for ArtifactType."}


@needs_pwsh
def test_a_blocked_ontology_stops_a_strict_deploy_before_provisioning_and_names_the_setting(tmp_path):
    out = probe_fabric_iq(tmp_path, "blocked", "available", strict=True, blocked_status="FAIL")
    assert out["Rows"] == ["ontology=FAIL", "data agent=PASS"]
    assert "-RequireFabricIQ" in out["Stopped"] and "an ontology" in out["Stopped"] and "nothing was provisioned" in out["Stopped"]
    assert "Users can create ontology (preview) items" in out["Stopped"]


@needs_pwsh
def test_a_blocked_data_agent_stops_a_strict_deploy_too(tmp_path):
    out = probe_fabric_iq(tmp_path, "available", "blocked", strict=True, blocked_status="FAIL")
    assert out["Rows"] == ["ontology=PASS", "data agent=FAIL"]
    assert "a data agent" in out["Stopped"] and "an ontology" not in out["Stopped"]


@needs_pwsh
def test_without_the_strict_option_a_blocked_ontology_is_only_a_warning(tmp_path):
    out = probe_fabric_iq(tmp_path, "blocked", "blocked", strict=False, blocked_status="WARN")
    assert out["Rows"] == ["ontology=WARN", "data agent=WARN"] and out["Stopped"] == ""


@needs_pwsh
@pytest.mark.parametrize(
    "ontology, agent, rows",
    [("available", "available", ["ontology=PASS", "data agent=PASS"]),
     ("paused", "paused", ["ontology=INFO", "data agent=INFO"]),
     ("unknown", "unknown", ["ontology=WARN", "data agent=WARN"])],
)
def test_a_strict_deploy_goes_on_unless_fabric_said_no(tmp_path, ontology, agent, rows):
    out = probe_fabric_iq(tmp_path, ontology, agent, strict=True, blocked_status="FAIL")
    assert out["Rows"] == rows and out["Stopped"] == ""


@needs_pwsh
def test_identifiers_of_items_in_a_deleted_workspace_are_dropped_but_the_workspace_values_stay(tmp_path):
    env = tmp_path / ".env"
    keep = ["AZURE_ENV_NAME=iq-showcase", "FABRIC_TENANT_ID=tenant-1", "FABRIC_WORKSPACE_ID=workspace-1", "FABRIC_CAPACITY_ID=capacity-1",
            "FABRIC_WORKSPACE_NAME=ContosoDIYWorkspace", "# kept comment", "AZURE_AI_SEARCH_SERVICE_ENDPOINT='https://search.example'"]
    stale = ["FABRIC_LAKEHOUSE_ID=lakehouse-1", "FABRIC_ONTOLOGY_ID=ontology-1", "FABRIC_ONTOLOGY_MCP_URL='https://fabric.example/ontology'",
             "FABRIC_DATA_AGENT_ID=agent-1", "FABRIC_DATA_AGENT_MCP_URL=https://fabric.example/agent", "FABRIC_REPORT_URL=https://app.example/report"]
    env.write_text("\n".join([*keep[:4], *stale[:3], keep[4], *stale[3:], *keep[5:]]) + "\n", encoding="utf-8")
    out = run_wrapper_functions(tmp_path, ["Clear-StaleFabricIdentifiers", "Get-FabricItemKeys", "Remove-DotEnvKeys", "Read-DotEnv", "Write-Note", "Hide-Id"], f"""
$DeepDive = '{tmp_path}'
Clear-StaleFabricIdentifiers
Clear-StaleFabricIdentifiers
[pscustomobject]@{{ Lines = @(Get-Content '{env}') }} | ConvertTo-Json -Compress
""")
    assert out["Lines"] == keep


# --- smoke test judging logic -----------------------------------------------------------------

def expectations():
    data = json.loads((LIVE / "expectations.json").read_text(encoding="utf-8"))
    return {check["id"]: check for check in data["foundryIq"] + data["fabricIq"] + data["fabricData"] + data["fabricAgent"]}


def test_expectations_are_well_formed():
    data = json.loads((LIVE / "expectations.json").read_text(encoding="utf-8"))
    checks = data["foundryIq"] + data["fabricIq"] + data["fabricData"] + data["fabricAgent"]
    assert len({c["id"] for c in checks}) == len(checks), "check ids must be unique"
    for check in checks:
        assert {"id", "name", "type"} <= set(check)
        assert any(key in check for key in ("expectAll", "expectAny", "expectRegex", "expectRows")), check["id"]
        if check["type"] == "tool":
            assert check["tool"]
        if check["type"] == "agent":
            assert check["question"]
        if "knownGap" in check:
            assert check["type"] == "agent", f"{check['id']}: only agent checks honor knownGap, so it would be ignored here"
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


# --- the data agent and the strict option -------------------------------------------------------

def test_the_data_agent_stock_check_expects_the_same_numbers_as_the_lakehouse_check():
    lakehouse, agent = expectations()["FABRIC-LH-2"]["expectRows"], expectations()["FABRIC-AGENT-3"]["expectAll"]
    for city in ("Seattle", "Tacoma", "Everett", "Spokane"):
        assert city in agent and lakehouse[city] in agent, f"the agent check and the lakehouse check disagree about {city}"


def mcp_tool(name, properties=None):
    return SimpleNamespace(name=name, inputSchema={"properties": properties or {}})


class ScriptedSession:
    """Enough of an MCP session for the data agent check: a tool list and one scripted answer per call (the last one repeats)."""

    def __init__(self, tools, *answers):
        self.tools, self.answers, self.asked = tools, list(answers), []

    async def list_tools(self):
        return SimpleNamespace(tools=self.tools)

    async def call_tool(self, name, arguments, read_timeout_seconds=None):
        self.asked.append((name, arguments))
        text, failed = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        return SimpleNamespace(isError=failed, content=[SimpleNamespace(type="text", text=text)])


def script_agent(monkeypatch, smoke, session, url="https://fabric.example/agent"):
    """Point run_fabric_agent at a scripted MCP session, and make its retries instant."""
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def opened(address, scope, *, redirects):
        yield session

    real_retries = smoke.with_retries
    monkeypatch.setattr(smoke, "open_session", opened)
    monkeypatch.setattr(smoke, "with_retries", lambda operation, attempts=2, delay=0: real_retries(operation, attempts, 0))
    monkeypatch.setattr(smoke, "setting", lambda name, default="": url if name == "FABRIC_DATA_AGENT_MCP_URL" else default)


def test_the_data_agent_tool_is_found_by_its_name_and_asked_through_the_argument_it_advertises():
    smoke = load_smoke()
    agent = mcp_tool("DataAgent_ContosoDIYDataAgent", {"userQuestion": {}})
    assert smoke.agent_tool([mcp_tool("other"), agent]) is agent
    assert smoke.agent_tool([mcp_tool("only_tool")]).name == "only_tool" and smoke.agent_tool([]) is None
    assert smoke.data_agent_arguments(agent, "how many?") == {"userQuestion": "how many?"}
    assert smoke.data_agent_arguments(mcp_tool("t", {"question": {}}), "how many?") == {"question": "how many?"}
    assert smoke.data_agent_arguments(mcp_tool("t"), "how many?") == {"userQuestion": "how many?"}


def test_the_data_agent_check_asks_the_question_and_judges_the_answer(monkeypatch):
    smoke, check = load_smoke(), expectations()["FABRIC-AGENT-1"]
    tools = [mcp_tool("DataAgent_X", {"userQuestion": {}})]
    session = ScriptedSession(tools, ("Total website revenue is $126,956.69 and the overall conversion rate is 12.25%.", False))
    script_agent(monkeypatch, smoke, session)
    (outcome,) = asyncio.run(smoke.run_fabric_agent([check], timeout=5))
    assert outcome.status == "PASS" and outcome.area == "Fabric IQ data agent"
    assert session.asked == [("DataAgent_X", {"userQuestion": check["question"]})]

    session = ScriptedSession(tools, ("Total website revenue is $126,956.69.", False))
    script_agent(monkeypatch, smoke, session)
    (outcome,) = asyncio.run(smoke.run_fabric_agent([check], timeout=5))
    assert outcome.status == "FAIL" and outcome.detail == "missing: 12.25"


def test_a_data_agent_that_answers_with_an_error_fails_with_that_error_after_three_attempts(monkeypatch):
    smoke, check = load_smoke(), expectations()["FABRIC-AGENT-1"]
    session = ScriptedSession([mcp_tool("DataAgent_X", {"userQuestion": {}})], ("Copilot is not enabled for this tenant", True))
    script_agent(monkeypatch, smoke, session)
    (outcome,) = asyncio.run(smoke.run_fabric_agent([check], timeout=5))
    assert outcome.status == "FAIL" and "Copilot is not enabled for this tenant" in outcome.detail
    assert len(session.asked) == 3


def test_the_data_agent_check_is_skipped_without_an_endpoint_or_on_a_paused_capacity(monkeypatch):
    smoke, checks = load_smoke(), [expectations()["FABRIC-AGENT-1"], expectations()["FABRIC-AGENT-2"]]
    session = ScriptedSession([mcp_tool("DataAgent_X")], ("never asked", False))
    script_agent(monkeypatch, smoke, session, url="")
    outcomes = asyncio.run(smoke.run_fabric_agent(checks, timeout=5))
    assert [o.status for o in outcomes] == ["SKIP", "SKIP"] and "FABRIC_DATA_AGENT_MCP_URL is not set" in outcomes[0].detail

    script_agent(monkeypatch, smoke, session)
    outcomes = asyncio.run(smoke.run_fabric_agent(checks, timeout=5, skip_reason=smoke.CAPACITY_NOT_RUNNING))
    assert [o.status for o in outcomes] == ["SKIP", "SKIP"] and {o.detail for o in outcomes} == {smoke.CAPACITY_NOT_RUNNING}
    assert session.asked == [], "a skipped check must not call the endpoint"


def test_a_known_gap_turns_a_wrong_agent_answer_into_a_warning_and_a_right_answer_still_passes(monkeypatch):
    smoke = load_smoke()
    base = {key: value for key, value in expectations()["FABRIC-AGENT-3"].items() if key != "knownGap"}
    gap = {**base, "knownGap": "the ontology source is unavailable"}
    tools = [mcp_tool("DataAgent_X", {"userQuestion": {}})]
    unavailable = ("The ontology datasource is currently unavailable.", False)

    script_agent(monkeypatch, smoke, ScriptedSession(tools, unavailable))
    (warned,) = asyncio.run(smoke.run_fabric_agent([gap], timeout=5))
    assert warned.status == "WARN" and warned.detail.startswith("known gap: the ontology source is unavailable (missing: Seattle")
    assert "currently unavailable" in warned.excerpt, "the evidence must still show what the agent said"

    script_agent(monkeypatch, smoke, ScriptedSession(tools, unavailable))
    (failed,) = asyncio.run(smoke.run_fabric_agent([base], timeout=5))
    assert failed.status == "FAIL", "without a known gap the same answer fails"

    right = ("Seattle: 30, Tacoma: 106, Everett: 72, Spokane: 48 units are available.", False)
    script_agent(monkeypatch, smoke, ScriptedSession(tools, right))
    (passed,) = asyncio.run(smoke.run_fabric_agent([gap], timeout=5))
    assert passed.status == "PASS", "a gap that closes needs no edit"

    script_agent(monkeypatch, smoke, ScriptedSession(tools, ("agent error", True)))
    (errored,) = asyncio.run(smoke.run_fabric_agent([gap], timeout=5))
    assert errored.status == "FAIL", "a known gap excuses a wrong answer, not an error"


def test_strict_mode_fails_a_skipped_fabric_iq_check_and_leaves_every_other_row_alone():
    smoke = load_smoke()
    rows = [
        smoke.Outcome("FABRIC-LH-1", "Fabric IQ data", "Tables", "SKIP", smoke.CAPACITY_NOT_RUNNING),
        smoke.Outcome("FABRIC-1", "Fabric IQ", "Ontology", "SKIP", "no endpoint"),
        smoke.Outcome("FABRIC-AGENT-1", "Fabric IQ data agent", "Data agent", "SKIP", "no endpoint"),
        smoke.Outcome("FABRIC-2", "Fabric IQ", "Ontology answer", "PASS", "found it"),
        smoke.Outcome("FOUNDRY-1", "Foundry IQ", "Tools", "SKIP", "not deployed"),
        smoke.Outcome("WORK-1", "Work IQ", "Not exercised", "SKIP", "needs a license"),
    ]
    smoke.require_fabric_iq(rows)
    assert [o.status for o in rows] == ["FAIL", "FAIL", "FAIL", "PASS", "SKIP", "SKIP"]
    assert rows[0].detail == f"required (--require-fabric-iq) but not verified: {smoke.CAPACITY_NOT_RUNNING}"
    assert rows[3].detail == "found it" and rows[5].detail == "needs a license"


def test_the_strict_option_turns_a_missing_data_agent_into_a_failing_exit_code(monkeypatch, tmp_path):
    smoke, report = load_smoke(), tmp_path / "report.json"
    healthy = [smoke.Outcome("FABRIC-LH-1", "Fabric IQ data", "Tables", "PASS", "found")]

    async def no_ontology_checks(checks, timeout, skip_reason=""):
        return []

    monkeypatch.setattr(smoke, "load_settings", lambda env_file: None)
    monkeypatch.setattr(smoke, "setting", lambda name, default="": default)
    monkeypatch.setattr(smoke, "run_fabric_data", lambda checks, table_wait: healthy)
    monkeypatch.setattr(smoke, "run_fabric", no_ontology_checks)
    base = ["--env-file", str(tmp_path / ".env"), "--only", "fabric", "--json-out", str(report)]
    assert smoke.main(base) == 0
    assert smoke.main([*base, "--require-fabric-iq"]) == 1
    rows = {row["id"]: row for row in json.loads(report.read_text(encoding="utf-8"))}
    assert rows["FABRIC-AGENT-1"]["status"] == "FAIL" and rows["FABRIC-AGENT-1"]["detail"].startswith("required (--require-fabric-iq)")
    assert rows["FABRIC-LH-1"]["status"] == "PASS"


def test_a_paused_capacity_skips_the_data_agent_checks_and_strict_mode_fails_them(monkeypatch, tmp_path):
    smoke, report = load_smoke(), tmp_path / "report.json"
    paused = [smoke.Outcome("FABRIC-LH-1", "Fabric IQ data", "Tables", "SKIP", smoke.CAPACITY_NOT_RUNNING)]
    session = ScriptedSession([mcp_tool("DataAgent_X")], ("never asked", False))
    script_agent(monkeypatch, smoke, session)
    monkeypatch.setattr(smoke, "load_settings", lambda env_file: None)
    monkeypatch.setattr(smoke, "run_fabric_data", lambda checks, table_wait: paused)
    base = ["--env-file", str(tmp_path / ".env"), "--only", "fabric", "--json-out", str(report)]
    assert smoke.main(base) == 0
    rows = {row["id"]: row for row in json.loads(report.read_text(encoding="utf-8"))}
    assert rows["FABRIC-AGENT-1"]["status"] == "SKIP" and rows["FABRIC-AGENT-1"]["detail"] == smoke.CAPACITY_NOT_RUNNING
    assert smoke.main([*base, "--require-fabric-iq"]) == 1
    assert session.asked == [], "a paused capacity must not reach the data agent"


# --- Work IQ and Web IQ checks --------------------------------------------------------------------

def lanes_module():
    load_smoke()  # puts scripts/live on sys.path
    import iq_lanes

    return iq_lanes


def work_sse(payload):
    return f"event: message\ndata: {json.dumps(payload)}\n\n"


def scripted_work_iq(monkeypatch, *replies):
    """Answer each Work IQ call with the next scripted (status, text); the last reply repeats."""
    lanes, seen, queue = lanes_module(), [], list(replies)

    def post(url, headers, body, timeout=60):
        seen.append({"url": url, "headers": headers, "body": body})
        status, text = queue.pop(0) if len(queue) > 1 else queue[0]
        return lanes.HttpResult(status, text)

    monkeypatch.setattr(lanes, "http_post", post)
    return seen


def work_checks():
    return json.loads((LIVE / "expectations.json").read_text(encoding="utf-8"))["workIq"]


def web_checks():
    return json.loads((LIVE / "expectations.json").read_text(encoding="utf-8"))["webIq"]


def test_the_work_iq_and_web_iq_expectations_are_well_formed_and_match_the_story():
    work, web = work_checks(), web_checks()
    assert [c["id"] for c in work] == ["WORK-1", "WORK-2"] and [c["id"] for c in web] == ["WEB-1", "WEB-2"]
    tools, ask = work
    assert tools["type"] == "tools" and "ask" in tools["expectAll"]
    assert ask["type"] == "ask" and ask["question"] and ask["expectAll"] and ask["expectAny"] and "Seed the Work IQ mailbox" in ask["needsSeed"]
    assert {c["path"] for c in web} == {"/search/web", "/search/news"} and all(c["query"] and c["minResults"] >= 1 for c in web)
    story = (ROOT / "samples" / "click-through" / "scenario.js").read_text(encoding="utf-8")
    for token in ask["expectAll"] + ask["expectAny"]:
        assert token.lower() in story.lower(), f"the click-through story no longer mentions {token!r}, which the Work IQ check asserts"


def test_work_iq_checks_are_skipped_with_the_reason_when_nobody_can_sign_in():
    smoke = load_smoke()
    rows = asyncio.run(smoke.run_work_iq(work_checks(), None, "run live-demo.ps1 -Action SignIn"))
    assert [(r.id, r.status, r.detail) for r in rows] == [("WORK-1", "SKIP", "run live-demo.ps1 -Action SignIn"), ("WORK-2", "SKIP", "run live-demo.ps1 -Action SignIn")]
    assert rows[0].area == "Work IQ"


def test_the_work_iq_checks_list_the_tools_then_find_the_seed_emails(monkeypatch):
    smoke = load_smoke()
    tools = work_sse({"jsonrpc": "2.0", "id": 1, "result": {"tools": [{"name": "ask"}, {"name": "fetch"}]}})
    answer = work_sse({"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": {"answer": "Three colleagues wrote about the hammer being out of stock in Seattle."}}})
    seen = scripted_work_iq(monkeypatch, (200, tools), (200, answer))
    rows = asyncio.run(smoke.run_work_iq(work_checks(), lambda: "user-token"))
    assert [(r.id, r.status) for r in rows] == [("WORK-1", "PASS"), ("WORK-2", "PASS")]
    assert [call["body"]["method"] for call in seen] == ["tools/list", "tools/call"] and seen[1]["body"]["params"]["name"] == "ask"
    assert all(call["headers"]["Authorization"] == "Bearer user-token" for call in seen)
    assert rows[0].excerpt == "tools: ask, fetch" and "hammer" in rows[1].excerpt.lower()


def test_work_iq_that_answers_without_the_seed_mail_is_a_warning_not_a_failure(monkeypatch):
    smoke = load_smoke()
    nothing = work_sse({"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": {"answer": "I could not find any recent email about that."}}})
    scripted_work_iq(monkeypatch, (200, work_sse({"jsonrpc": "2.0", "id": 1, "result": {"tools": [{"name": "ask"}]}})), (200, nothing))
    rows = asyncio.run(smoke.run_work_iq(work_checks(), lambda: "t"))
    assert [r.status for r in rows] == ["PASS", "WARN"]
    assert rows[1].detail.startswith("Work IQ answered, but the three seed emails are not in") and "missing: hammer" in rows[1].detail


@pytest.mark.parametrize("status, expected, fragment", [(403, "FAIL", "Copilot credits"), (401, "SKIP", "Sign in again"), (500, "FAIL", "HTTP 500")])
def test_work_iq_refusals_fail_with_the_fix_and_an_expired_sign_in_skips(monkeypatch, status, expected, fragment):
    smoke = load_smoke()
    scripted_work_iq(monkeypatch, (status, json.dumps({"error": {"message": "scripted"}})))
    rows = asyncio.run(smoke.run_work_iq(work_checks(), lambda: "t"))
    assert {r.status for r in rows} == {expected} and all(fragment in r.detail for r in rows)


def test_a_used_up_work_iq_credit_quota_fails_the_seed_email_check_with_the_fix(monkeypatch):
    smoke = load_smoke()
    quota = work_sse({"jsonrpc": "2.0", "id": 1, "error": {"message": "The caller has exhausted the AI credit quota for WorkIQ."}})
    scripted_work_iq(monkeypatch, (200, work_sse({"jsonrpc": "2.0", "id": 1, "result": {"tools": [{"name": "ask"}]}})), (200, quota))
    rows = asyncio.run(smoke.run_work_iq(work_checks(), lambda: "t"))
    assert [r.status for r in rows] == ["PASS", "FAIL"]
    assert "exhausted the AI credit quota" in rows[1].detail and "administrator" in rows[1].detail


def test_a_sign_in_that_expires_between_the_checks_skips_the_rest(monkeypatch):
    smoke, lanes = load_smoke(), lanes_module()

    def expired():
        raise lanes.SignInRequired("sign in again")

    rows = asyncio.run(smoke.run_work_iq(work_checks(), expired))
    assert [r.status for r in rows] == ["FAIL", "SKIP"] and rows[1].detail == "sign in again"


WEB_RESULTS = {"webResults": [{"title": "Foundry IQ", "url": "https://learn.example.com/a", "content": "A knowledge base groups sources."}]}


def test_web_iq_checks_are_skipped_without_a_key_and_pass_with_cited_results(monkeypatch):
    smoke = load_smoke()
    monkeypatch.setattr(smoke, "setting", lambda name, default="": default)
    import iq_common

    monkeypatch.setattr(iq_common, "setting", lambda name, default="": default)
    rows = asyncio.run(smoke.run_web_iq(web_checks()))
    assert [r.status for r in rows] == ["SKIP", "SKIP"] and "WEB_IQ_KEY" in rows[0].detail
    monkeypatch.setattr(iq_common, "setting", lambda name, default="": "secret-key" if name == "WEB_IQ_KEY" else default)
    seen = scripted_work_iq(monkeypatch, (200, json.dumps(WEB_RESULTS)))
    rows = asyncio.run(smoke.run_web_iq(web_checks()))
    assert [r.status for r in rows] == ["PASS", "PASS"] and rows[0].detail == "1 results, each with a URL"
    assert [call["url"].rsplit("/", 1)[-1] for call in seen] == ["web", "news"] and seen[0]["headers"]["x-apikey"] == "secret-key"
    assert "secret-key" not in json.dumps([r.__dict__ for r in rows])


def test_web_iq_results_that_cannot_be_cited_or_a_refused_key_fail(monkeypatch):
    smoke = load_smoke()
    import iq_common

    monkeypatch.setattr(iq_common, "setting", lambda name, default="": "secret-key" if name == "WEB_IQ_KEY" else default)
    scripted_work_iq(monkeypatch, (200, json.dumps({"webResults": [{"title": "No link", "url": "", "content": "x"}]})))
    uncited = asyncio.run(smoke.run_web_iq(web_checks()))
    assert {r.status for r in uncited} == {"FAIL"} and "without a URL" in uncited[0].detail
    scripted_work_iq(monkeypatch, (200, json.dumps({"webResults": []})))
    assert "0 results, expected at least 1" in asyncio.run(smoke.run_web_iq(web_checks()))[0].detail
    scripted_work_iq(monkeypatch, (401, json.dumps({"userMessage": "The key is not valid."})))
    refused = asyncio.run(smoke.run_web_iq(web_checks()))
    assert {r.status for r in refused} == {"FAIL"} and "The key is not valid." in refused[0].detail


def test_strict_mode_is_per_area_so_a_missing_work_iq_sign_in_does_not_fail_a_web_iq_run():
    smoke = load_smoke()
    rows = [smoke.Outcome("WORK-1", "Work IQ", "Tools", "SKIP", "not signed in"), smoke.Outcome("WEB-1", "Web IQ", "Search", "SKIP", "no key"),
            smoke.Outcome("FABRIC-1", "Fabric IQ", "Ontology", "SKIP", "no endpoint"), smoke.Outcome("WORK-2", "Work IQ", "Mail", "PASS", "found it")]
    smoke.require_areas(rows, "work")
    assert [r.status for r in rows] == ["FAIL", "SKIP", "SKIP", "PASS"]
    assert rows[0].detail == "required (--require-work-iq) but not verified: not signed in"
    smoke.require_areas(rows, "web")
    assert rows[1].status == "FAIL" and rows[2].status == "SKIP"


def test_the_strict_options_turn_a_missing_sign_in_or_key_into_a_failing_exit_code(monkeypatch, tmp_path):
    smoke, report = load_smoke(), tmp_path / "report.json"
    import iq_common

    monkeypatch.setattr(smoke, "load_settings", lambda env_file: None)
    monkeypatch.setattr(iq_common, "setting", lambda name, default="": default)
    monkeypatch.setattr(smoke, "work_iq_gate", lambda: (None, "run live-demo.ps1 -Action SignIn"))
    base = ["--env-file", str(tmp_path / ".env"), "--json-out", str(report)]
    assert smoke.main([*base, "--only", "work"]) == 0 and smoke.main([*base, "--only", "web"]) == 0
    assert smoke.main([*base, "--only", "work", "--require-work-iq"]) == 1
    rows = {row["id"]: row for row in json.loads(report.read_text(encoding="utf-8"))}
    assert rows["WORK-1"]["status"] == "FAIL" and "run live-demo.ps1 -Action SignIn" in rows["WORK-1"]["detail"]
    assert smoke.main([*base, "--only", "web", "--require-web-iq"]) == 1
    assert smoke.main([*base, "--only", "web", "--require-work-iq"]) == 0, "requiring Work IQ must not fail a Web IQ-only run"


# --- the wrapper's Work IQ and Web IQ actions -----------------------------------------------------

@needs_pwsh
@pytest.mark.parametrize("flags, message", [(("-RequireWorkIQ", "-Only", "foundry"), "-RequireWorkIQ cannot be combined with -Only foundry"),
                                            (("-RequireWebIQ", "-Only", "work"), "-RequireWebIQ cannot be combined with -Only work"),
                                            (("-RequireFabricIQ", "-Only", "web"), "-RequireFabricIQ cannot be combined with -Only web")])
def test_a_strict_option_cannot_be_combined_with_an_area_that_never_looks_at_it(tmp_path, flags, message):
    result = plan(tmp_path, {"fabric": "create"}, flags=flags)
    assert result.returncode != 0 and message in result.stdout + result.stderr
    assert plan(tmp_path, {"fabric": "create"}, flags=("-RequireWorkIQ", "-Only", "work")).returncode == 0


@needs_pwsh
def test_the_plan_lists_the_actions_for_the_live_app_work_iq_and_web_iq(tmp_path):
    out = plan(tmp_path).stdout
    for action in ("-Action App", "-Action WorkIqSetup", "-Action SignIn", "-Action WebIqSetup", "-Action WebIqKey"):
        assert action in out


@needs_pwsh
def test_the_web_iq_account_name_is_stable_global_friendly_and_tied_to_the_subscription(tmp_path):
    out = run_wrapper_functions(tmp_path, ["Get-WebIqAccountName"], """
$Cfg = @{ SubscriptionId = 'aaaaaaaa-1111-4111-8111-111111111111' }
$first = Get-WebIqAccountName; $again = Get-WebIqAccountName
$Cfg = @{ SubscriptionId = 'bbbbbbbb-2222-4222-8222-222222222222' }
[pscustomobject]@{ First = $first; Again = $again; Other = (Get-WebIqAccountName) } | ConvertTo-Json -Compress
""")
    assert out["First"] == out["Again"] != out["Other"]
    assert re.fullmatch(r"webiq[0-9a-f]{10}", out["First"])


SETUP_NAMES = ["Invoke-WebIqSetup", "Get-WebIqAccountName", "Get-ErrorText", "Write-Step", "Write-Note", "Hide-Id", "Get-Identity"]
SETUP_PRELUDE = """
$Cfg = @{ SubscriptionId = 'sub-1'; ResourceGroup = 'rg-demo' }
$ArmBase = 'https://arm.example'; $ArmScope = 'arm'; $WebIqApi = '2026-06-01-preview'
$script:state = 'NotRegistered'; $script:created = $false; $script:puts = [System.Collections.Generic.List[object]]::new(); $script:registered = 0
function Get-Identity { }
function Write-Step([string]$Text) { }
function Write-Note([string]$Text) { }
function Invoke-Api { param([string]$Uri, [string]$Scope, [string]$Method = 'GET', $Body = $null)
    if ($Uri -like '*/resourcegroups/rg-demo[?]*') { return [pscustomobject]@{ Status = 200; Body = [pscustomobject]@{} } }
    if ($Uri -like '*/providers/Microsoft.WebIQ/register[?]*') { $script:registered++; $script:state = 'Registered'; return [pscustomobject]@{ Status = 200; Body = $null } }
    if ($Uri -like '*/providers/Microsoft.WebIQ[?]*') { return [pscustomobject]@{ Status = 200; Body = [pscustomobject]@{ registrationState = $script:state } } }
    if ($Method -eq 'PUT') { $script:puts.Add(@{ Uri = $Uri; Body = $Body }); return & $script:put }
    if ($script:created) { return [pscustomobject]@{ Status = 200; Body = [pscustomobject]@{ properties = [pscustomobject]@{ provisioningState = 'Succeeded' } } } }
    [pscustomobject]@{ Status = 404; Body = $null } }
"""


def run_web_iq_setup(tmp_path, put_answer):
    return run_wrapper_functions(tmp_path, SETUP_NAMES, SETUP_PRELUDE + f"""
$script:put = {{ {put_answer} }}
$threw = ''
try {{ Invoke-WebIqSetup *> $null }} catch {{ $threw = $_.Exception.Message }}
[pscustomobject]@{{ Threw = $threw; Registered = $script:registered; Puts = @($script:puts | ForEach-Object {{ [pscustomobject]@{{ Uri = $_.Uri; Body = $_.Body }} }}) }} | ConvertTo-Json -Depth 8 -Compress
""")


@needs_pwsh
def test_web_iq_setup_registers_the_provider_and_creates_the_account_the_way_microsoft_documents(tmp_path):
    out = run_web_iq_setup(tmp_path, "$script:created = $true; [pscustomobject]@{ Status = 201; Body = $null }")
    assert out["Threw"] == "" and out["Registered"] == 1 and len(out["Puts"]) == 1
    put = out["Puts"][0]
    assert re.search(r"/subscriptions/sub-1/resourceGroups/rg-demo/providers/Microsoft\.WebIQ/accounts/webiq[0-9a-f]{10}\?api-version=2026-06-01-preview$", put["Uri"])
    assert put["Body"] == {"location": "global", "kind": "WebIQ.Grounding", "sku": {"name": "G3"}, "properties": {"statisticsEnabled": False}}


@needs_pwsh
def test_web_iq_setup_explains_a_subscription_that_web_iq_is_not_enabled_for(tmp_path):
    refusal = "[pscustomobject]@{ Status = 400; Body = [pscustomobject]@{ error = [pscustomobject]@{ message = 'The feature is not enabled for the selected subscription.' } } }"
    out = run_web_iq_setup(tmp_path, refusal)
    assert "Web IQ is not enabled for this subscription" in out["Threw"] and "paid subscription" in out["Threw"] and "account representative" in out["Threw"]
    other = run_web_iq_setup(tmp_path, "[pscustomobject]@{ Status = 500; Body = 'boom' }")
    assert "Creating the Web IQ account failed (HTTP 500)" in other["Threw"] and "enabled" not in other["Threw"].lower().split("failed")[0]


KEY_NAMES = ["Invoke-WebIqKey", "Merge-DotEnv", "Read-DotEnv", "Write-Step", "Write-Note", "Hide-Id"]


def run_web_iq_key(tmp_path, key, status):
    env = tmp_path / "sample.env"
    env.write_text("AZURE_ENV_NAME=iq-showcase\n", encoding="utf-8")
    out = run_wrapper_functions(tmp_path, KEY_NAMES, f"""
$DeepDive = '{tmp_path}'
Move-Item '{env}' '{tmp_path / ".env"}' -Force
$env:WEB_IQ_KEY = '{key}'
function Write-Step([string]$Text) {{ }}
function Invoke-RestMethod {{ param($Uri, $Method, $Headers, $ContentType, $Body, [switch]$SkipHttpErrorCheck, $StatusCodeVariable)
    $script:seen = @{{ Uri = $Uri; Key = $Headers['x-apikey']; Body = $Body }}
    Set-Variable -Name $StatusCodeVariable -Value {status} -Scope 1
    if ({status} -eq 200) {{ [pscustomobject]@{{ webResults = @([pscustomobject]@{{ title = 'one' }}) }} }} else {{ [pscustomobject]@{{ userMessage = 'The key is not valid.' }} }} }}
$threw = ''
try {{ $shown = Invoke-WebIqKey 6>&1 | Out-String }} catch {{ $threw = $_.Exception.Message; $shown = '' }}
[pscustomobject]@{{ Threw = $threw; Shown = $shown; Seen = $script:seen; Env = @(Get-Content '{tmp_path / ".env"}') }} | ConvertTo-Json -Depth 6 -Compress
""")
    return out


@needs_pwsh
def test_a_web_iq_key_is_checked_with_one_search_and_saved_only_when_it_works(tmp_path):
    out = run_web_iq_key(tmp_path, "key-0123456789", 200)
    assert out["Threw"] == "" and out["Seen"]["Uri"] == "https://api.microsoft.ai/v3/search/web" and out["Seen"]["Key"] == "key-0123456789"
    assert json.loads(out["Seen"]["Body"])["maxResults"] == 1
    assert out["Env"] == ["AZURE_ENV_NAME=iq-showcase", "WEB_IQ_KEY=key-0123456789"]
    assert "key-0123456789" not in out["Shown"], "the key must never be echoed"


@needs_pwsh
def test_a_refused_web_iq_key_is_not_saved_and_not_echoed(tmp_path):
    out = run_web_iq_key(tmp_path, "key-0123456789", 401)
    assert "HTTP 401" in out["Threw"] and "The key is not valid." in out["Threw"] and "was not saved" in out["Threw"]
    assert "key-0123456789" not in out["Threw"] and out["Env"] == ["AZURE_ENV_NAME=iq-showcase"]


@needs_pwsh
@pytest.mark.parametrize("name, kept", [("IQDeepDive-WorkIQ-search-abc", False), ("A different application", True)])
def test_teardown_deletes_only_the_work_iq_app_the_wrapper_created(tmp_path, name, kept):
    env, record = tmp_path / ".env", tmp_path / "work-iq-signin.local.json"
    env.write_text("KEEP=1\nWORK_IQ_SEARCH_ENTRA_APP_ID=app-1\nWORK_IQ_SEARCH_ENTRA_TENANT_ID=tenant-1\nWORK_IQ_SEARCH_FEDERATED_CREDENTIAL_ID=fic-1\n", encoding="utf-8")
    record.write_text("{}", encoding="utf-8")
    out = run_wrapper_functions(tmp_path, ["Remove-WorkIqApp", "Remove-DotEnvKeys", "Read-DotEnv", "Write-Step", "Write-Note", "Hide-Id"], f"""
$DeepDive = '{tmp_path}'; $GraphBase = 'https://graph.example'; $GraphScope = 'graph'; $WorkIqSignInRecord = '{record}'
function Write-Step([string]$Text) {{ }}
$script:answer = {{ param($Uri, $Method)
    if ($Method -eq 'DELETE') {{ return [pscustomobject]@{{ Status = 204; Body = $null }} }}
    [pscustomobject]@{{ Status = 200; Body = [pscustomobject]@{{ id = 'object-1'; displayName = '{name}' }} }} }}
Remove-WorkIqApp *> $null
[pscustomobject]@{{ Calls = @($script:calls); Env = @(Get-Content '{env}'); Record = (Test-Path '{record}') }} | ConvertTo-Json -Compress
""")
    deleted = any(call.startswith("DELETE https://graph.example/applications/object-1") for call in out["Calls"])
    assert deleted is not kept
    assert out["Record"] is kept and (out["Env"] == ["KEEP=1"]) is not kept
