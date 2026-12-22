#Requires -Version 7.0
<#
.SYNOPSIS
  Deploys, tests and tears down the live Microsoft IQ demo on Microsoft's public sample data.

.DESCRIPTION
  One entry point over two public Microsoft sample repositories, pinned in upstream.lock.json:
    iqdeepdive  provisions a Foundry project, Azure AI Search knowledge bases over sample HR documents
                and an optional Fabric lakehouse and ontology for a fictional home-improvement retailer.
    iq-series   adds a second knowledge base (NASA Earth at Night) and ready-to-run cookbook settings.
  Both repositories share one Foundry project, one Search service and one set of model deployments.

  Identity: the Azure Developer CLI (azd) is the only authority. Every token is requested for the
  tenant in your identifiers file and its tenant claim is verified, so the ambient az login (which may
  point at another tenant) is never used.

  Actions
    Plan         Print the resolved settings and the steps. Makes no network calls.
    Check        Read-only preflight: tools, identity, subscription, roles, quota, Fabric, Work IQ and Web IQ readiness.
                 With -ProbeFabricIQ it also creates and deletes a throwaway Fabric item to learn whether
                 ontologies and data agents can be created in your workspace.
    Deploy       Check, fetch the pinned sources, provision, seed, write settings, record outputs.
    Test         Run the live smoke test (Foundry IQ, Fabric IQ, Work IQ and Web IQ) against the deployed environment.
    App          Start the live app: one local web page that asks all four IQs one question and shows their answers.
    WorkIqSetup  Create or reuse the Microsoft Entra app that Work IQ needs, with tenant-wide consent (Global Administrator).
    SignIn       Sign in to Work IQ once and keep the sign-in for the app and the smoke test.
    WebIqSetup   Register the Web IQ resource provider and create the Web IQ account in the demo resource group.
    WebIqKey     Save a Web IQ API key (prompted, never echoed) in the sample's git-ignored .env and check that it works.
    Pause        Suspend the Fabric capacity (stops its hourly billing).
    Resume       Resume the Fabric capacity.
    Teardown     Delete the Fabric workspace the sample created and the Work IQ Entra app this script created, then every Azure resource (azd down --purge).

.PARAMETER IdsFile
  Path to the identifiers file. Defaults to demo-ids.local.json in the repository root.

.PARAMETER Only
  Test only: limit the smoke test to one area (all, foundry, fabric, work or web).

.PARAMETER SkipFabric
  Do not create or use Fabric items, whatever the identifiers file says.

.PARAMETER SkipIqSeries
  Do not seed the IQ Series sample or write its cookbook settings.

.PARAMETER ShowIds
  Print full identifiers instead of masked ones (the default masks GUIDs, which is safer when sharing a screen).

.PARAMETER RequireFabricIQ
  Treat the Fabric IQ items (ontology and data agent) as required. Deploy stops before provisioning when Fabric will not
  create an ontology or a data agent in this tenant, and Test fails instead of skipping any Fabric check it cannot run.

.PARAMETER RequireWorkIQ
  Test only: fail, instead of skipping, every Work IQ check that cannot run (no Work IQ app, or nobody has signed in).

.PARAMETER RequireWebIQ
  Test only: fail, instead of skipping, every Web IQ check that cannot run (no WEB_IQ_KEY).

.PARAMETER ProbeFabricIQ
  Check only: create and delete a throwaway ontology and data agent in the demo workspace to see whether the tenant allows them.
  Deploy does the same once its workspace exists, which is the case with an existing Fabric capacity.

.PARAMETER DeviceCode
  SignIn only: sign in with a code you type at a Microsoft page instead of a browser window, for a machine without a browser.

.PARAMETER Port
  App only: the local port (default 8787; 0 picks a free one).

.PARAMETER NoBrowser
  App only: do not open the page in the default browser.

.PARAMETER Force
  Teardown only: skip the typed confirmation.

.EXAMPLE
  ./scripts/live/live-demo.ps1 -Action Check

.EXAMPLE
  ./scripts/live/live-demo.ps1 -Action Deploy

.EXAMPLE
  ./scripts/live/live-demo.ps1 -Action App
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory, Position = 0)]
    [ValidateSet('Plan', 'Check', 'Deploy', 'Test', 'App', 'WorkIqSetup', 'SignIn', 'WebIqSetup', 'WebIqKey', 'Pause', 'Resume', 'Teardown')]
    [string]$Action,

    [string]$IdsFile,

    [ValidateSet('all', 'foundry', 'fabric', 'work', 'web')]
    [string]$Only = 'all',

    [switch]$SkipFabric,
    [switch]$SkipIqSeries,
    [switch]$ShowIds,
    [switch]$RequireFabricIQ,
    [switch]$RequireWorkIQ,
    [switch]$RequireWebIQ,
    [switch]$ProbeFabricIQ,
    [switch]$DeviceCode,
    [ValidateRange(0, 65535)][int]$Port = 8787,
    [switch]$NoBrowser,
    [switch]$Force
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
if ([Console]::IsOutputRedirected) { $PSStyle.OutputRendering = 'PlainText' }

$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$Work = Join-Path $Root '.upstream'
$DeepDive = Join-Path $Work 'iqdeepdive'
$IqSeries = Join-Path $Work 'iq-series'
if (-not $IdsFile) { $IdsFile = Join-Path $Root 'demo-ids.local.json' }
$Lock = Get-Content -Raw (Join-Path $PSScriptRoot 'upstream.lock.json') | ConvertFrom-Json

$ArmBase = 'https://management.azure.com'
$ArmScope = 'https://management.azure.com/.default'
$FabricBase = 'https://api.fabric.microsoft.com/v1'
$FabricScope = 'https://api.fabric.microsoft.com/.default'
$GraphBase = 'https://graph.microsoft.com/v1.0'
$GraphScope = 'https://graph.microsoft.com/.default'
$CapacityApi = '2023-11-01'
$WebIqApi = '2026-06-01-preview'
$WorkIqSignInRecord = Join-Path $Root 'work-iq-signin.local.json'
$GuidPattern = '[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'

$script:Results = [System.Collections.Generic.List[object]]::new()
$script:Tokens = @{}
$script:Identity = $null
$script:FabricCapacityId = $null
$script:FabricWorkspaceId = $null

# ----------------------------------------------------------------------------------------------
# Output helpers
# ----------------------------------------------------------------------------------------------
function Hide-Id([string]$Value) {
    if ($ShowIds -or [string]::IsNullOrEmpty($Value)) { return $Value }
    [regex]::Replace($Value, $GuidPattern, { param($m) $m.Value.Substring(0, 8) + '-****' })
}

function Write-Step([string]$Text) { Write-Host "`n==> $Text" -ForegroundColor Cyan }
function Write-Note([string]$Text) { Write-Host "    $(Hide-Id $Text)" -ForegroundColor DarkGray }

function Add-Result {
    param(
        [string]$Area, [string]$Check,
        [ValidateSet('PASS', 'WARN', 'FAIL', 'INFO')][string]$Status,
        [string]$Detail, [string]$Fix = ''
    )
    $script:Results.Add([pscustomobject]@{ Area = $Area; Check = $Check; Status = $Status; Detail = (Hide-Id $Detail); Fix = $Fix })
}

function Show-Results {
    $paint = { param($status)
        if ([Console]::IsOutputRedirected) { return $status }
        $color = switch ($status) { 'PASS' { $PSStyle.Foreground.Green } 'WARN' { $PSStyle.Foreground.Yellow } 'FAIL' { $PSStyle.Foreground.Red } default { $PSStyle.Foreground.Cyan } }
        "$color$status$($PSStyle.Reset)"
    }
    $script:Results | ForEach-Object {
        [pscustomobject]@{ Area = $_.Area; Check = $_.Check; Status = (& $paint $_.Status); Detail = $_.Detail }
    } | Format-Table -AutoSize -Wrap | Out-String -Width 220 | Write-Host

    $counts = $script:Results | Group-Object Status -AsHashTable -AsString
    $n = { param($k) if ($counts.ContainsKey($k)) { $counts[$k].Count } else { 0 } }
    Write-Host ("Summary: {0} pass, {1} warn, {2} fail, {3} info" -f (& $n 'PASS'), (& $n 'WARN'), (& $n 'FAIL'), (& $n 'INFO'))

    $fixes = $script:Results | Where-Object { $_.Status -in 'WARN', 'FAIL' -and $_.Fix }
    if ($fixes) {
        Write-Host "`nHow to fix:"
        foreach ($f in $fixes) { Write-Host ("  [{0}] {1} / {2}: {3}" -f $f.Status, $f.Area, $f.Check, $f.Fix) }
    }
}

# ----------------------------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------------------------
function Get-Setting($Table, [string]$Path, $Default = $null) {
    $node = $Table
    foreach ($part in $Path.Split('.')) {
        if ($node -is [System.Collections.IDictionary] -and $node.Contains($part)) { $node = $node[$part] } else { return $Default }
    }
    if ($null -eq $node) { return $Default }
    if ($node -is [string] -and ($node.Trim() -eq '' -or $node -match '^<.*>$')) { return $Default }
    $node
}

function Read-Config {
    if (-not (Test-Path $IdsFile)) {
        throw "No identifiers file at '$IdsFile'. Copy demo-ids.template.json to demo-ids.local.json and set tenant.tenantId and tenant.subscriptionId."
    }
    $ids = Get-Content -Raw $IdsFile | ConvertFrom-Json -AsHashtable
    $cfg = [ordered]@{
        TenantId         = Get-Setting $ids 'tenant.tenantId'
        SubscriptionId   = Get-Setting $ids 'tenant.subscriptionId'
        EnvName          = Get-Setting $ids 'deployment.environmentName' 'iq-showcase'
        Location         = Get-Setting $ids 'deployment.location' 'swedencentral'
        SearchSku        = Get-Setting $ids 'deployment.searchSku' 'basic'
        FabricMode       = if ($SkipFabric) { 'none' } else { Get-Setting $ids 'deployment.fabric' 'create' }
        FabricCapacity   = Get-Setting $ids 'deployment.fabricCapacityName'
        FabricCapacityRg = Get-Setting $ids 'deployment.fabricCapacityResourceGroup'
        SeedIqSeries     = (-not $SkipIqSeries) -and [bool](Get-Setting $ids 'deployment.seedIqSeries' $true)
        Python           = Get-Setting $ids 'deployment.python'
    }
    $cfg.ResourceGroup = Get-Setting $ids 'deployment.resourceGroup' ("rg-" + $cfg.EnvName)

    foreach ($key in 'TenantId', 'SubscriptionId') {
        if (-not $cfg[$key] -or $cfg[$key] -notmatch "^$GuidPattern$") {
            throw "tenant.$($key.Substring(0,1).ToLower() + $key.Substring(1)) in '$IdsFile' must be a GUID. Replace the placeholder with the value for your own demo tenant."
        }
    }
    if ($cfg.EnvName -notmatch '^[a-z][a-z0-9-]{1,18}[a-z0-9]$') {
        throw "deployment.environmentName '$($cfg.EnvName)' must be 3-20 characters: lowercase letters, digits and hyphens, starting with a letter."
    }
    if ($cfg.SearchSku -notin 'basic', 'standard', 'standard2', 'standard3', 'storage_optimized_l1', 'storage_optimized_l2') {
        throw "deployment.searchSku '$($cfg.SearchSku)' is not a supported Search SKU for the pinned template."
    }
    if ($cfg.FabricMode -notin 'create', 'existing', 'none') {
        throw "deployment.fabric must be create, existing or none (found '$($cfg.FabricMode)')."
    }
    if ($RequireFabricIQ -and $cfg.FabricMode -eq 'none') {
        throw '-RequireFabricIQ needs Fabric items: remove -SkipFabric, or set deployment.fabric to create or existing.'
    }
    if ($RequireFabricIQ -and $Only -in 'foundry', 'work', 'web') {
        throw "-RequireFabricIQ cannot be combined with -Only $Only, which never looks at Fabric."
    }
    if ($RequireWorkIQ -and $Only -in 'foundry', 'fabric', 'web') {
        throw "-RequireWorkIQ cannot be combined with -Only $Only, which never looks at Work IQ."
    }
    if ($RequireWebIQ -and $Only -in 'foundry', 'fabric', 'work') {
        throw "-RequireWebIQ cannot be combined with -Only $Only, which never looks at Web IQ."
    }
    if ($cfg.FabricMode -eq 'existing' -and (-not $cfg.FabricCapacity -or -not $cfg.FabricCapacityRg)) {
        throw "deployment.fabric is 'existing': set deployment.fabricCapacityName and deployment.fabricCapacityResourceGroup."
    }
    $cfg
}

function Resolve-PythonRequest {
    if ($Cfg.Python) { return $Cfg.Python }
    # Windows on Arm has no native wheel for every locked package (for example cryptography), so use x64 Python.
    if ($IsWindows -and [System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture -eq 'Arm64') { return 'cpython-3.13-windows-x86_64-none' }
    '3.13'
}

# ----------------------------------------------------------------------------------------------
# Native commands, tokens and REST
# ----------------------------------------------------------------------------------------------
function Invoke-Native {
    param([Parameter(Mandatory)][string]$File, [string[]]$Arguments = @())
    $output = & $File @Arguments 2>&1
    if ($LASTEXITCODE -ne 0) { throw "'$File $($Arguments -join ' ')' failed (exit $LASTEXITCODE):`n$(($output | Out-String).Trim())" }
    $output
}

function ConvertFrom-Jwt([string]$Token) {
    $payload = $Token.Split('.')[1].Replace('-', '+').Replace('_', '/')
    $payload += '=' * ((4 - $payload.Length % 4) % 4)
    [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($payload)) | ConvertFrom-Json
}

function Get-AzdToken([string]$Scope) {
    $cached = $script:Tokens[$Scope]
    if ($cached -and $cached.Expires -gt [DateTimeOffset]::UtcNow.AddMinutes(5)) { return $cached.Token }
    $raw = & azd auth token --scope $Scope --tenant-id $Cfg.TenantId --output json 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "azd could not issue a token for the target tenant. Sign in with: azd auth login --tenant-id <tenant id from $IdsFile>`n$(($raw | Out-String).Trim())"
    }
    $token = ($raw | ConvertFrom-Json).token
    $claims = ConvertFrom-Jwt $token
    if ($claims.tid -ne $Cfg.TenantId) {
        throw "azd issued a token for tenant $(Hide-Id $claims.tid), not the target tenant $(Hide-Id $Cfg.TenantId). Run: azd auth login --tenant-id <tenant id from $IdsFile>"
    }
    $script:Tokens[$Scope] = @{ Token = $token; Expires = [DateTimeOffset]::FromUnixTimeSeconds([long]$claims.exp) }
    $token
}

function Get-Identity {
    if ($script:Identity) { return $script:Identity }
    $claims = ConvertFrom-Jwt (Get-AzdToken $ArmScope)
    $upn = if ($claims.PSObject.Properties['upn']) { $claims.upn } elseif ($claims.PSObject.Properties['unique_name']) { $claims.unique_name } else { '' }
    $isApp = $claims.PSObject.Properties['idtyp'] -and $claims.idtyp -eq 'app'
    $script:Identity = [pscustomobject]@{ ObjectId = $claims.oid; Upn = $upn; Type = $(if ($isApp) { 'ServicePrincipal' } else { 'User' }) }
    $script:Identity
}

function Invoke-Api {
    param([string]$Uri, [string]$Scope, [string]$Method = 'GET', $Body = $null)
    $request = @{
        Uri = $Uri; Method = $Method; SkipHttpErrorCheck = $true; StatusCodeVariable = 'status'
        Headers = @{ Authorization = "Bearer $(Get-AzdToken $Scope)" }
    }
    if ($null -ne $Body) { $request.Body = ($Body | ConvertTo-Json -Depth 20 -Compress); $request.ContentType = 'application/json' }
    $status = 0
    for ($attempt = 1; ; $attempt++) {
        try { $response = Invoke-RestMethod @request; break }
        catch {
            $transport = $_.Exception -is [System.Net.Http.HttpRequestException] -or $_.Exception -is [System.Threading.Tasks.TaskCanceledException]
            if (-not $transport -or $attempt -ge 3) { throw }
            Start-Sleep -Seconds (2 * $attempt)
        }
    }
    [pscustomobject]@{ Status = [int]$status; Body = $response }
}

function Get-ErrorText($Response) {
    if ($Response.Body -is [string]) { return $Response.Body }
    if ($Response.Body -and $Response.Body.PSObject.Properties['error']) {
        $e = $Response.Body.error
        if ($e -is [string]) { return $e }
        if ($e.PSObject.Properties['message']) { return $e.message }
    }
    ($Response.Body | ConvertTo-Json -Depth 4 -Compress)
}

# ----------------------------------------------------------------------------------------------
# azd environment helpers
# ----------------------------------------------------------------------------------------------
function Get-AzdValues {
    if (-not (Test-Path $DeepDive)) { return @{} }
    Push-Location $DeepDive
    try {
        $raw = & azd env get-values -e $Cfg.EnvName --output json 2>$null
        if ($LASTEXITCODE -ne 0 -or -not $raw) { return @{} }
        ($raw | Out-String | ConvertFrom-Json -AsHashtable)
    } finally { Pop-Location }
}

function Read-DotEnv([string]$Path) {
    $map = [ordered]@{}
    if (Test-Path $Path) {
        foreach ($line in Get-Content $Path) {
            if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$') { $map[$Matches[1]] = $Matches[2].Trim().Trim('"').Trim("'") }
        }
    }
    $map
}

function Merge-DotEnv([string]$Path, [System.Collections.IDictionary]$Values) {
    $lines = [System.Collections.Generic.List[string]]::new()
    if (Test-Path $Path) { foreach ($line in Get-Content $Path) { $lines.Add($line) } }
    foreach ($key in $Values.Keys) {
        $at = -1
        for ($i = 0; $i -lt $lines.Count; $i++) { if ($lines[$i] -match "^\s*$([regex]::Escape($key))\s*=") { $at = $i; break } }
        if ($at -ge 0) { $lines[$at] = "$key=$($Values[$key])" } else { $lines.Add("$key=$($Values[$key])") }
    }
    Set-Content -Path $Path -Value $lines -Encoding utf8NoBOM
}

function Get-VenvPython([string]$Project) {
    $windows = Join-Path $Project '.venv/Scripts/python.exe'
    if (Test-Path $windows) { return $windows }
    Join-Path $Project '.venv/bin/python'
}

# ----------------------------------------------------------------------------------------------
# Fabric capacity helpers
# ----------------------------------------------------------------------------------------------
function Get-CapacityTarget {
    switch ($Cfg.FabricMode) {
        'existing' { return @{ Name = $Cfg.FabricCapacity; ResourceGroup = $Cfg.FabricCapacityRg } }
        'create' {
            $name = (Get-AzdValues)['FABRIC_CAPACITY_NAME']
            if (-not $name) { throw 'No Fabric capacity is recorded in the azd environment yet. Run -Action Deploy first.' }
            return @{ Name = $name; ResourceGroup = $Cfg.ResourceGroup }
        }
        default { return $null }
    }
}

function Get-ArmCapacity($Target) {
    Invoke-Api "$ArmBase/subscriptions/$($Cfg.SubscriptionId)/resourceGroups/$($Target.ResourceGroup)/providers/Microsoft.Fabric/capacities/$($Target.Name)?api-version=$CapacityApi" $ArmScope
}

function Set-CapacityState([ValidateSet('resume', 'suspend')][string]$Verb) {
    $target = Get-CapacityTarget
    if (-not $target) { Write-Note 'No Fabric capacity is configured; nothing to do.'; return }
    $wanted = if ($Verb -eq 'resume') { 'Active' } else { 'Paused' }
    $current = Get-ArmCapacity $target
    if ($current.Status -ne 200) { throw "Cannot read capacity '$($target.Name)' (HTTP $($current.Status)): $(Get-ErrorText $current)" }
    if ($current.Body.properties.state -eq $wanted) { Write-Note "Capacity '$($target.Name)' is already $wanted."; return }
    $uri = "$ArmBase/subscriptions/$($Cfg.SubscriptionId)/resourceGroups/$($target.ResourceGroup)/providers/Microsoft.Fabric/capacities/$($target.Name)/$($Verb)?api-version=$CapacityApi"
    $r = Invoke-Api $uri $ArmScope 'POST'
    if ($r.Status -notin 200, 202) { throw "Could not $Verb capacity '$($target.Name)' (HTTP $($r.Status)): $(Get-ErrorText $r)" }
    $deadline = (Get-Date).AddMinutes(10)
    do {
        Start-Sleep -Seconds 10
        $state = (Get-ArmCapacity $target).Body.properties.state
        Write-Note "Capacity '$($target.Name)' is $state"
    } while ($state -ne $wanted -and (Get-Date) -lt $deadline)
    if ($state -ne $wanted) { throw "Capacity '$($target.Name)' did not reach $wanted within 10 minutes (last state: $state)." }
}

function Get-FabricWorkspaceByName([string]$Name) {
    $uri = "$FabricBase/workspaces"
    for ($page = 0; $uri -and $page -lt 50; $page++) {
        $r = Invoke-Api $uri $FabricScope
        if ($r.Status -ne 200) { throw "Cannot list Fabric workspaces (HTTP $($r.Status)): $(Get-ErrorText $r)" }
        $found = @($r.Body.value | Where-Object { $_.displayName -eq $Name })
        if ($found.Count -gt 0) { return $found[0] }
        $uri = if ($r.Body.PSObject.Properties['continuationUri'] -and $r.Body.continuationUri) { $r.Body.continuationUri } else { $null }
    }
    $null
}

function Initialize-FabricWorkspace {
    $name = $Lock.fabric.workspaceName
    if (-not $script:FabricCapacityId) { throw "The Fabric capacity '$($Cfg.FabricCapacity)' was not resolved. Run -Action Check and fix any FAIL rows." }
    $workspace = Get-FabricWorkspaceByName $name
    if ($workspace) {
        if ($workspace.PSObject.Properties['capacityId'] -and $workspace.capacityId -and $workspace.capacityId -ne $script:FabricCapacityId) {
            throw "A Fabric workspace named '$name' already exists on a different capacity. Rename or delete it, or set deployment.fabric to create."
        }
        Write-Note "reusing the Fabric workspace '$name'"
        return $workspace.id
    }
    $created = Invoke-Api "$FabricBase/workspaces" $FabricScope 'POST' @{ displayName = $name; capacityId = $script:FabricCapacityId }
    if ($created.Status -notin 200, 201) { throw "Could not create the Fabric workspace '$name' on capacity '$($Cfg.FabricCapacity)' (HTTP $($created.Status)): $(Get-ErrorText $created)" }
    Write-Note "created the Fabric workspace '$name' on capacity '$($Cfg.FabricCapacity)'"
    $created.Body.id
}

# The sample records what it creates in its .env, its scripts trust those values, and the completeness check after provisioning
# only asks whether an identifier is present. Identifiers of items in a deleted workspace must therefore not survive into a new
# one: keep the tenant, workspace and capacity values this script manages and drop the other identifiers and links.
function Get-FabricItemKeys([System.Collections.IDictionary]$DotEnv) {
    @($DotEnv.Keys | Where-Object { $_ -match '^FABRIC_.*(_ID|_URL)$' -and $_ -notin 'FABRIC_TENANT_ID', 'FABRIC_WORKSPACE_ID', 'FABRIC_CAPACITY_ID' })
}

function Remove-DotEnvKeys([string]$Path, [string[]]$Keys) {
    if ($Keys.Count -eq 0 -or -not (Test-Path $Path)) { return }
    $pattern = '^\s*(' + (($Keys | ForEach-Object { [regex]::Escape($_) }) -join '|') + ')\s*='
    Set-Content -Path $Path -Value @(Get-Content $Path | Where-Object { $_ -notmatch $pattern }) -Encoding utf8NoBOM
}

function Clear-StaleFabricIdentifiers {
    $path = Join-Path $DeepDive '.env'
    $stale = @(Get-FabricItemKeys (Read-DotEnv $path))
    if ($stale.Count -eq 0) { return }
    Remove-DotEnvKeys $path $stale
    Write-Note "removed $($stale.Count) Fabric item identifiers from the sample's .env, because the items they name are gone"
}

function Get-FabricIqFix([string]$Kind) {
    switch ($Kind) {
        'ontology' { 'In the Fabric admin portal, open Tenant settings and enable "Users can create ontology (preview) items" (and confirm "Users can create Fabric items" is on). A change can take up to 15 minutes, so run -Action Check -ProbeFabricIQ until this passes, then re-run -Action Deploy.' }
        default { 'Enable "Users can create Fabric items" in the Fabric admin portal. Answering questions also needs "Users can use Copilot and other features powered by Azure OpenAI" and a capacity of F2 or larger; a change can take up to an hour.' }
    }
}

# Fabric's error bodies carry the useful sentence in moreDetails or message; the rest is request bookkeeping.
function Get-FabricErrorMessage($Response) {
    $body = $Response.Body
    if ($body -and $body -isnot [string]) {
        if ($body.PSObject.Properties['moreDetails'] -and @($body.moreDetails).Count -gt 0) { return [string]@($body.moreDetails)[0].message }
        if ($body.PSObject.Properties['message']) { return [string]$body.message }
    }
    Get-ErrorText $Response
}

# Fabric answers 403 FeatureNotAvailable when it will not create an item type; for the ontology that is most likely its tenant
# setting being off. The documentation names no read-only way to ask, and an empty create request is rejected as invalid input
# whether or not the feature is on, so the probe creates a throwaway item and deletes it again. Item names stay letters and digits:
# the ontology rejects a hyphen in its name with 400 InvalidInput, which would hide the answer to the question being asked.
function Test-FabricItemType([string]$WorkspaceId, [string]$Collection, [string]$ProbeName) {
    $uri = "$FabricBase/workspaces/$WorkspaceId/$Collection"
    $created = $null
    try {
        $r = Invoke-Api $uri $FabricScope 'POST' @{ displayName = $ProbeName; description = 'Temporary availability probe. Safe to delete.' }
        $code = if ($r.Body -and $r.Body.PSObject.Properties['errorCode']) { [string]$r.Body.errorCode } else { '' }
        if ($r.Status -in 200, 201) {
            $created = $r.Body.id
            return [pscustomobject]@{ State = 'available'; Detail = 'a throwaway item was created and deleted' }
        }
        if ($r.Status -eq 202) {
            for ($i = 0; $i -lt 12 -and -not $created; $i++) {
                Start-Sleep -Seconds 5
                $found = @((Invoke-Api $uri $FabricScope).Body.value | Where-Object { $_.displayName -eq $ProbeName })
                if ($found.Count -gt 0) { $created = $found[0].id }
            }
            return [pscustomobject]@{ State = 'available'; Detail = $(if ($created) { 'a throwaway item was created and deleted' } else { "the create was accepted; delete '$ProbeName' in the Fabric portal if it appears" }) }
        }
        if ($r.Status -eq 403 -and $code -eq 'FeatureNotAvailable') { return [pscustomobject]@{ State = 'blocked'; Detail = 'Fabric answered 403 FeatureNotAvailable' } }
        if ($code -eq 'CapacityNotActive') { return [pscustomobject]@{ State = 'paused'; Detail = 'the Fabric capacity is not running' } }
        [pscustomobject]@{ State = 'unknown'; Detail = "HTTP $($r.Status) $code $(Get-FabricErrorMessage $r)".Trim() }
    } finally {
        if ($created) {
            $d = Invoke-Api "$uri/$created" $FabricScope 'DELETE'
            if ($d.Status -notin 200, 204) { Write-Host "    Could not delete the probe item '$ProbeName' (HTTP $($d.Status)); delete it in the Fabric portal." -ForegroundColor Yellow }
        }
    }
}

function Test-FabricIq([string]$WorkspaceId, [ValidateSet('WARN', 'FAIL')][string]$BlockedStatus = 'FAIL') {
    $states = @{}
    foreach ($p in @(@{ Check = 'ontology'; Collection = 'ontologies'; Name = 'ZzProbeOntologyDeleteMe'; Fix = 'ontology' },
                     @{ Check = 'data agent'; Collection = 'dataAgents'; Name = 'ZzProbeDataAgentDeleteMe'; Fix = 'dataAgent' })) {
        $r = Test-FabricItemType $WorkspaceId $p.Collection $p.Name
        $states[$p.Check] = $r.State
        switch ($r.State) {
            'available' { Add-Result 'Fabric IQ' $p.Check 'PASS' $r.Detail }
            'blocked'   { Add-Result 'Fabric IQ' $p.Check $BlockedStatus "$($r.Detail); this tenant does not allow it yet" (Get-FabricIqFix $p.Fix) }
            'paused'    { Add-Result 'Fabric IQ' $p.Check 'INFO' "$($r.Detail); run -Action Resume and probe again" }
            default     { Add-Result 'Fabric IQ' $p.Check 'WARN' "could not be checked: $($r.Detail)" }
        }
    }
    [pscustomobject]@{ Ontology = $states['ontology']; DataAgent = $states['data agent'] }
}

# The opt-in probe of Check: the workspace must already exist, because nothing can be created in a workspace that is not there.
function Test-FabricIqProbe {
    $name = $Lock.fabric.workspaceName
    try { $workspace = Get-FabricWorkspaceByName $name } catch { Add-Result 'Fabric IQ' 'probe' 'WARN' "could not list the Fabric workspaces: $($_.Exception.Message.Split("`n")[0])"; return }
    if (-not $workspace) { Add-Result 'Fabric IQ' 'probe' 'INFO' "no workspace named '$name' yet; Deploy probes as soon as it has created one"; return }
    $null = Test-FabricIq $workspace.id 'FAIL'
}

# With -RequireFabricIQ, stop before the long provisioning step when Fabric will not create an ontology or a data agent. A probe
# that could not settle the question does not stop it: the completeness check after provisioning still reports any missing item.
function Assert-FabricIqAvailable($Probe) {
    if (-not $RequireFabricIQ) { return }
    $items = @(
        @{ Label = 'an ontology'; State = $Probe.Ontology; Fix = 'ontology' }
        @{ Label = 'a data agent'; State = $Probe.DataAgent; Fix = 'dataAgent' }
    )
    $blocked = @($items | Where-Object { $_.State -eq 'blocked' })
    if ($blocked.Count -eq 0) { return }
    throw "Fabric IQ is required (-RequireFabricIQ), but Fabric will not create $($blocked.Label -join ' or ') in this workspace, so nothing was provisioned. $(($blocked | ForEach-Object { Get-FabricIqFix $_.Fix }) -join ' ')"
}

# ----------------------------------------------------------------------------------------------
# Preflight checks
# ----------------------------------------------------------------------------------------------
function Test-Tools {
    $first = { param($cmd, $argList) ((& $cmd @argList 2>&1) | Select-Object -First 1).ToString().Trim() }
    foreach ($tool in @(@('git', '--version'), @('uv', '--version'), @('azd', 'version'))) {
        if (Get-Command $tool[0] -ErrorAction SilentlyContinue) {
            Add-Result 'Tools' $tool[0] 'PASS' (& $first $tool[0] @($tool[1]))
        } else {
            Add-Result 'Tools' $tool[0] 'FAIL' 'not found on PATH' "Install $($tool[0]) and reopen the shell."
        }
    }
    Add-Result 'Tools' 'pwsh' 'PASS' "PowerShell $($PSVersionTable.PSVersion)"
    Add-Result 'Tools' 'python request' 'INFO' "uv will use '$(Resolve-PythonRequest)' for the sample environments"
    try {
        $installed = (& azd extension list --installed --output json 2>$null | Out-String | ConvertFrom-Json).id
        foreach ($id in 'azure.ai.agents', 'azure.ai.connections') {
            if ($installed -contains $id) { Add-Result 'Tools' "azd extension $id" 'PASS' 'installed' }
            else { Add-Result 'Tools' "azd extension $id" 'FAIL' 'not installed' "azd extension install $id" }
        }
    } catch {
        Add-Result 'Tools' 'azd extensions' 'WARN' 'could not list azd extensions' 'azd extension list --installed'
    }
}

function Test-Identity {
    try {
        $id = Get-Identity
        Add-Result 'Identity' 'azd tenant' 'PASS' "azd is signed in to the target tenant as $($id.Upn) ($($id.Type))"
    } catch {
        Add-Result 'Identity' 'azd tenant' 'FAIL' ($_.Exception.Message.Split("`n")[0]) 'azd auth login --tenant-id <tenant id from your identifiers file>'
        return $false
    }
    $ambient = & az account show --query tenantId -o tsv 2>$null
    if ($LASTEXITCODE -eq 0 -and $ambient -and $ambient.Trim() -ne $Cfg.TenantId) {
        Add-Result 'Identity' 'az CLI (informational)' 'INFO' 'the ambient az login points at a different tenant; this script never uses it'
    }
    $true
}

function Test-Subscription {
    $r = Invoke-Api "$ArmBase/subscriptions/$($Cfg.SubscriptionId)?api-version=2022-12-01" $ArmScope
    if ($r.Status -ne 200) {
        Add-Result 'Subscription' 'access' 'FAIL' "HTTP $($r.Status): $(Get-ErrorText $r)" 'Check tenant.subscriptionId and that the signed-in account can see it.'
        return $false
    }
    $ok = $r.Body.state -eq 'Enabled' -and $r.Body.tenantId -eq $Cfg.TenantId
    Add-Result 'Subscription' 'state and tenant' $(if ($ok) { 'PASS' } else { 'FAIL' }) "$($r.Body.displayName): state $($r.Body.state), tenant match: $($r.Body.tenantId -eq $Cfg.TenantId)" 'Use a subscription that is Enabled and belongs to the target tenant.'

    $oid = (Get-Identity).ObjectId
    $roles = Invoke-Api "$ArmBase/subscriptions/$($Cfg.SubscriptionId)/providers/Microsoft.Authorization/roleAssignments?api-version=2022-04-01&`$filter=assignedTo('$oid')" $ArmScope
    if ($roles.Status -eq 200) {
        $known = @{
            '8e3af657-a8ff-443c-a75c-2fe8c4bcb635' = 'Owner'; 'b24988ac-6180-42a0-ab88-20f7382dd24c' = 'Contributor'
            '18d7d88d-d35e-4fb5-a5c3-7773c20a72d9' = 'User Access Administrator'; 'f58310d9-a9f6-439a-9e8d-f62e7b41a168' = 'Role Based Access Control Administrator'
        }
        $mine = @($roles.Body.value | ForEach-Object { $known[($_.properties.roleDefinitionId -split '/')[-1]] } | Where-Object { $_ } | Sort-Object -Unique)
        $enough = ($mine -contains 'Owner') -or (($mine -contains 'Contributor') -and ($mine -contains 'User Access Administrator' -or $mine -contains 'Role Based Access Control Administrator'))
        Add-Result 'Subscription' 'roles' $(if ($enough) { 'PASS' } else { 'WARN' }) "built-in roles found: $($mine -join ', ')" 'Provisioning creates role assignments, so Owner (or Contributor plus User Access Administrator) is required.'
    } else {
        Add-Result 'Subscription' 'roles' 'WARN' "could not read role assignments (HTTP $($roles.Status))" 'Confirm you are Owner, or Contributor plus User Access Administrator, on the subscription.'
    }
    $true
}

function Test-Providers {
    $r = Invoke-Api "$ArmBase/subscriptions/$($Cfg.SubscriptionId)/providers?api-version=2021-04-01" $ArmScope
    if ($r.Status -ne 200) { Add-Result 'Subscription' 'resource providers' 'WARN' "HTTP $($r.Status)"; return }
    $needed = @('Microsoft.CognitiveServices', 'Microsoft.Search', 'Microsoft.Storage', 'Microsoft.OperationalInsights', 'Microsoft.Insights')
    if ($Cfg.FabricMode -ne 'none') { $needed += 'Microsoft.Fabric' }
    foreach ($ns in $needed) {
        $p = $r.Body.value | Where-Object { $_.namespace -eq $ns }
        $state = if ($p) { $p.registrationState } else { 'Unknown' }
        if ($state -eq 'Registered') { Add-Result 'Providers' $ns 'PASS' 'Registered' }
        else { Add-Result 'Providers' $ns 'WARN' $state "az provider register --namespace $ns (ARM also registers it on first use if your role allows)." }
    }
}

function Test-Quota {
    $r = Invoke-Api "$ArmBase/subscriptions/$($Cfg.SubscriptionId)/providers/Microsoft.CognitiveServices/locations/$($Cfg.Location)/usages?api-version=2024-10-01" $ArmScope
    if ($r.Status -ne 200) { Add-Result 'Quota' 'model usage' 'WARN' "HTTP $($r.Status): $(Get-ErrorText $r)" 'Check quota in the Foundry portal.'; return }
    foreach ($model in $Lock.models) {
        $u = $r.Body.value | Where-Object { $_.name.value -eq $model.usageName }
        if (-not $u) {
            Add-Result 'Quota' $model.usageName 'FAIL' "not offered in $($Cfg.Location)" "Choose a region that offers it (deployment.location) or request access."
            continue
        }
        $free = [double]$u.limit - [double]$u.currentValue
        Add-Result 'Quota' $model.usageName $(if ($free -ge $model.capacity) { 'PASS' } else { 'FAIL' }) "$free free of $($u.limit) in $($Cfg.Location); the template needs $($model.capacity)" 'Request quota or pick another region (deployment.location).'
    }
}

function Test-Fabric {
    if ($Cfg.FabricMode -eq 'none') { Add-Result 'Fabric' 'mode' 'INFO' 'Fabric is skipped; the Fabric IQ lane will not be deployed'; return }
    $r = Invoke-Api "$FabricBase/capacities" $FabricScope
    if ($r.Status -ne 200) {
        Add-Result 'Fabric' 'API access' 'FAIL' "HTTP $($r.Status): $(Get-ErrorText $r)" 'Confirm the account has a Fabric or Power BI license and that Fabric APIs are enabled for it.'
        return
    }
    Add-Result 'Fabric' 'API access' 'PASS' "$(@($r.Body.value).Count) capacity(ies) visible to this account"
    if ($Cfg.FabricMode -eq 'create') {
        Add-Result 'Fabric' 'capacity' 'INFO' 'an F2 capacity will be created by the template; billing starts when it is created'
        return
    }
    $cap = @($r.Body.value) | Where-Object { $_.displayName -eq $Cfg.FabricCapacity }
    if (-not $cap) {
        Add-Result 'Fabric' 'capacity' 'FAIL' "'$($Cfg.FabricCapacity)' is not visible to this account" 'Use a capacity you administer, or set deployment.fabric to create.'
        return
    }
    $script:FabricCapacityId = $cap.id
    $arm = Get-ArmCapacity @{ Name = $Cfg.FabricCapacity; ResourceGroup = $Cfg.FabricCapacityRg }
    $state = if ($arm.Status -eq 200) { $arm.Body.properties.state } else { "unreadable (HTTP $($arm.Status))" }
    Add-Result 'Fabric' 'capacity' 'PASS' "'$($cap.displayName)' $($cap.sku) in $($cap.region), state: $state" ''
    if ($state -ne 'Active') { Add-Result 'Fabric' 'capacity state' 'INFO' "capacity is $state; Deploy and Resume will start it, Pause will stop it again" }
}

function Test-WorkIqReadiness {
    $areaName = 'Work IQ (optional)'
    $probe = {
        param([string]$Name, [scriptblock]$Body)
        try { & $Body } catch { Add-Result $areaName $Name 'INFO' "could not be checked: $($_.Exception.Message.Split("`n")[0])" }
    }
    & $probe 'Work IQ enabled in tenant' {
        $sp = Invoke-Api "$GraphBase/servicePrincipals(appId='$($Lock.workIq.applicationId)')?`$select=displayName" $GraphScope
        if ($sp.Status -eq 200) { Add-Result $areaName 'Work IQ enabled in tenant' 'INFO' "service principal present ($($sp.Body.displayName))" }
        else { Add-Result $areaName 'Work IQ enabled in tenant' 'INFO' "service principal not found (HTTP $($sp.Status)); a Global Administrator must enable Work IQ" }
    }
    & $probe 'Microsoft 365 Copilot license' {
        $lic = Invoke-Api "$GraphBase/me/licenseDetails?`$select=skuPartNumber" $GraphScope
        if ($lic.Status -eq 200) {
            $copilot = @($lic.Body.value | Where-Object { $_.skuPartNumber -match 'COPILOT' })
            Add-Result $areaName 'Microsoft 365 Copilot license' 'INFO' $(if ($copilot) { 'assigned' } else { 'not assigned (not needed when the tenant pays for Work IQ per use with Copilot credits)' })
        } else { Add-Result $areaName 'Microsoft 365 Copilot license' 'INFO' "could not be read (HTTP $($lic.Status))" }
    }
    & $probe 'Entra roles' {
        $roles = Invoke-Api "$GraphBase/me/transitiveMemberOf/microsoft.graph.directoryRole?`$select=displayName" $GraphScope
        if ($roles.Status -eq 200) {
            $names = @($roles.Body.value.displayName)
            Add-Result $areaName 'Entra roles' 'INFO' $(if ($names) { $names -join ', ' } else { 'none (the one-time Work IQ app setup needs a Global Administrator)' })
        } else { Add-Result $areaName 'Entra roles' 'INFO' "could not be read (HTTP $($roles.Status))" }
    }
    $dotenv = Read-DotEnv (Join-Path $DeepDive '.env')
    Add-Result $areaName 'Work IQ app' 'INFO' $(if ($dotenv['WORK_IQ_SEARCH_ENTRA_APP_ID']) { 'created (WORK_IQ_SEARCH_ENTRA_APP_ID is set)' } else { 'not created yet: run -Action WorkIqSetup' })
    Add-Result $areaName 'Work IQ sign-in' 'INFO' $(if (Test-Path $WorkIqSignInRecord) { 'saved (-Action Test and -Action App sign in silently)' } else { 'not saved yet: run -Action SignIn' })

    $webArea = 'Web IQ (optional)'
    & { try {
        $sub = $Cfg.SubscriptionId
        $provider = Invoke-Api "$ArmBase/subscriptions/$sub/providers/Microsoft.WebIQ?api-version=2021-04-01" $ArmScope
        Add-Result $webArea 'Microsoft.WebIQ provider' 'INFO' $(if ($provider.Status -eq 200) { $provider.Body.registrationState } else { "could not be read (HTTP $($provider.Status))" })
        $account = Invoke-Api "$ArmBase/subscriptions/$sub/resourceGroups/$($Cfg.ResourceGroup)/providers/Microsoft.WebIQ/accounts/$(Get-WebIqAccountName)?api-version=$WebIqApi" $ArmScope
        Add-Result $webArea 'Web IQ account' 'INFO' $(if ($account.Status -eq 200) { "present ($(Get-WebIqAccountName))" } else { 'not created: run -Action WebIqSetup (it needs a paid subscription that Web IQ is enabled for)' })
    } catch { Add-Result $webArea 'Web IQ account' 'INFO' "could not be checked: $($_.Exception.Message.Split("`n")[0])" } }
    Add-Result $webArea 'WEB_IQ_KEY' 'INFO' $(if ($dotenv.Contains('WEB_IQ_KEY') -and $dotenv['WEB_IQ_KEY']) { 'present in the sample .env' } else { 'not set: create a key in the Web IQ Developer Portal, then run -Action WebIqKey' })
}

function Invoke-Check {
    $script:Results.Clear()
    Write-Step 'Preflight'
    Test-Tools
    if (Test-Identity) {
        if (Test-Subscription) {
            Test-Providers
            Test-Quota
            Test-Fabric
            if ($ProbeFabricIQ -and $Cfg.FabricMode -ne 'none') { Test-FabricIqProbe }
        }
        Test-WorkIqReadiness
    }
    Show-Results
    -not ($script:Results | Where-Object Status -eq 'FAIL')
}

# ----------------------------------------------------------------------------------------------
# Deploy
# ----------------------------------------------------------------------------------------------
function Sync-Source([string]$Name) {
    $source = $Lock.sources.$Name
    $dir = Join-Path $Work $Name
    if (-not (Test-Path (Join-Path $dir '.git'))) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        Invoke-Native git @('-C', $dir, 'init', '--quiet') | Out-Null
        Invoke-Native git @('-C', $dir, 'remote', 'add', 'origin', $source.url) | Out-Null
    }
    $head = (& git -C $dir rev-parse HEAD 2>$null)
    if ($LASTEXITCODE -ne 0 -or "$head".Trim() -ne $source.commit) {
        Write-Note "fetching $Name at $($source.commit.Substring(0, 10))"
        Invoke-Native git @('-C', $dir, 'fetch', '--depth', '1', '--quiet', 'origin', $source.commit) | Out-Null
        Invoke-Native git @('-C', $dir, '-c', 'advice.detachedHead=false', 'checkout', '--quiet', '--force', 'FETCH_HEAD') | Out-Null
    }
    $head = (Invoke-Native git @('-C', $dir, 'rev-parse', 'HEAD') | Select-Object -First 1).ToString().Trim()
    if ($head -ne $source.commit) { throw "$Name is at $head, expected the pinned commit $($source.commit)." }
    Write-Note "$Name is at the pinned commit $($head.Substring(0, 10))"
}

function Initialize-UvProject([string]$Dir) {
    $env:UV_PYTHON = Resolve-PythonRequest
    Push-Location $Dir
    try {
        $locked = & uv sync --locked 2>&1
        if ($LASTEXITCODE -eq 0) { Write-Note 'Python environment ready (exact upstream lock).'; return }
        Write-Note 'The upstream lock file does not match your configured package index; re-locking against it (same versions).'
        $relocked = & uv sync 2>&1
        if ($LASTEXITCODE -ne 0) { throw "uv sync failed.`n--locked:`n$(($locked | Out-String).Trim())`nre-lock:`n$(($relocked | Out-String).Trim())" }
        Write-Note 'Python environment ready (re-locked).'
    } finally { Pop-Location }
}

function Set-AzdEnvironment {
    Push-Location $DeepDive
    try {
        $existing = @(& azd env list --output json 2>$null | Out-String | ConvertFrom-Json) | Where-Object { $_.Name -eq $Cfg.EnvName }
        if (-not $existing) {
            Invoke-Native azd @('env', 'new', $Cfg.EnvName, '--subscription', $Cfg.SubscriptionId, '--location', $Cfg.Location, '--no-prompt') | Out-Null
            Write-Note "created azd environment '$($Cfg.EnvName)'"
        } else {
            $current = Get-AzdValues
            if ($current['AZURE_SUBSCRIPTION_ID'] -and $current['AZURE_SUBSCRIPTION_ID'] -ne $Cfg.SubscriptionId) {
                throw "azd environment '$($Cfg.EnvName)' already targets a different subscription. Choose another deployment.environmentName or delete that environment."
            }
            Write-Note "reusing azd environment '$($Cfg.EnvName)'"
        }
        foreach ($entry in (Get-AzdSettings).GetEnumerator()) {
            Invoke-Native azd @('env', 'set', '-e', $Cfg.EnvName, $entry.Key, [string]$entry.Value) | Out-Null
        }
        Write-Note "$((Get-AzdSettings).Count) settings applied"
    } finally { Pop-Location }
}

function Get-AzdSettings([switch]$ForPlan) {
    $settings = [ordered]@{
        AZURE_TENANT_ID          = $Cfg.TenantId
        AZURE_SUBSCRIPTION_ID    = $Cfg.SubscriptionId
        AZURE_LOCATION           = $Cfg.Location
        AZURE_RESOURCE_GROUP     = $Cfg.ResourceGroup
        AZURE_AI_SEARCH_SKU_NAME = $Cfg.SearchSku
        ENABLE_FABRIC_CAPACITY   = ($Cfg.FabricMode -eq 'create').ToString().ToLower()
        ENABLE_FABRIC_ITEMS      = ($Cfg.FabricMode -ne 'none').ToString().ToLower()
    }
    if ($Cfg.FabricMode -ne 'none') { $settings.FABRIC_TENANT_ID = $Cfg.TenantId }
    if ($Cfg.FabricMode -eq 'create') { $settings.FABRIC_ADMIN_UPN = if ($ForPlan) { '<signed-in user>' } else { (Get-Identity).Upn } }
    if ($Cfg.FabricMode -eq 'existing') { $settings.FABRIC_WORKSPACE_ID = if ($script:FabricWorkspaceId) { $script:FabricWorkspaceId } else { '<resolved during Deploy>' } }
    $settings
}

function Invoke-IqSeriesSeed($Values) {
    $seedDir = Join-Path $IqSeries 'infra/scripts'
    $env:SEARCH_ENDPOINT = $Values['AZURE_AI_SEARCH_SERVICE_ENDPOINT']
    $env:AOAI_ENDPOINT = $Values['AZURE_OPENAI_ENDPOINT']
    $env:EMBEDDING_MODEL = 'text-embedding-3-large'
    $env:EMBEDDING_DEPLOYMENT = $Values['AZURE_OPENAI_EMBEDDING_DEPLOYMENT']
    $env:GPT_MODEL = $Values['AZURE_OPENAI_CHATGPT_MODEL_NAME']
    $env:GPT_DEPLOYMENT = $Values['AZURE_OPENAI_CHATGPT_DEPLOYMENT']
    $env:AZURE_TENANT_ID = $Cfg.TenantId
    $env:AZURE_TOKEN_CREDENTIALS = 'AzureDeveloperCliCredential'
    $env:UV_PYTHON = Resolve-PythonRequest
    try {
        Push-Location $IqSeries
        & uv run --no-project --isolated --with-requirements (Join-Path $seedDir 'requirements.txt') python (Join-Path $seedDir 'seed_data.py')
        if ($LASTEXITCODE -ne 0) { throw "The IQ Series seeder failed (exit $LASTEXITCODE). Fix the error above and re-run -Action Deploy; seeding is idempotent." }
    } finally {
        Pop-Location
        'SEARCH_ENDPOINT', 'AOAI_ENDPOINT', 'EMBEDDING_MODEL', 'EMBEDDING_DEPLOYMENT', 'GPT_MODEL', 'GPT_DEPLOYMENT', 'AZURE_TOKEN_CREDENTIALS' | ForEach-Object { Remove-Item "Env:$_" -ErrorAction SilentlyContinue }
    }
}

function Write-CookbookSettings($Values) {
    $lines = @(
        "SEARCH_ENDPOINT=$($Values['AZURE_AI_SEARCH_SERVICE_ENDPOINT'])"
        "AOAI_ENDPOINT=$($Values['AZURE_OPENAI_ENDPOINT'])"
        'AOAI_EMBEDDING_MODEL=text-embedding-3-large'
        "AOAI_EMBEDDING_DEPLOYMENT=$($Values['AZURE_OPENAI_EMBEDDING_DEPLOYMENT'])"
        "AOAI_GPT_MODEL=$($Values['AZURE_OPENAI_CHATGPT_MODEL_NAME'])"
        "AOAI_GPT_DEPLOYMENT=$($Values['AZURE_OPENAI_CHATGPT_DEPLOYMENT'])"
        "FOUNDRY_PROJECT_ENDPOINT=$($Values['FOUNDRY_PROJECT_ENDPOINT'])"
        "FOUNDRY_MODEL_DEPLOYMENT_NAME=$($Values['AZURE_AI_MODEL_DEPLOYMENT_NAME'])"
        "FOUNDRY_PROJECT_RESOURCE_ID=$($Values['AZURE_AI_PROJECT_ID'])"
        'AZURE_AI_SEARCH_CONNECTION_NAME=azure-ai-search-connection'
    )
    $written = 0
    foreach ($cookbook in Get-ChildItem (Join-Path $IqSeries 'Foundry-IQ') -Directory -ErrorAction SilentlyContinue) {
        $target = Join-Path $cookbook.FullName 'cookbook'
        if (Test-Path $target) { Set-Content -Path (Join-Path $target '.env') -Value $lines -Encoding utf8NoBOM; $written++ }
    }
    Write-Note "cookbook settings written for $written Foundry IQ episode(s) (episode 2 also needs a Blob connection of your own)"
}

function Update-IdsFile($Values, $DotEnv) {
    $ids = Get-Content -Raw $IdsFile | ConvertFrom-Json -AsHashtable
    $set = {
        param($path, $value)
        if ($null -eq $value -or $value -eq '') { return }
        $node = $ids
        $parts = $path.Split('.')
        foreach ($p in $parts[0..($parts.Count - 2)]) {
            if (-not ($node.Contains($p) -and $node[$p] -is [System.Collections.IDictionary])) { $node[$p] = [ordered]@{} }
            $node = $node[$p]
        }
        $node[$parts[-1]] = $value
    }
    & $set 'foundryIq.projectEndpoint' $Values['FOUNDRY_PROJECT_ENDPOINT']
    & $set 'foundryIq.searchServiceName' $Values['AZURE_AI_SEARCH_SERVICE_NAME']
    & $set 'foundryIq.knowledgeBaseName' $Lock.knowledgeBases.hr
    if ($Cfg.SeedIqSeries) { & $set 'foundryIq.iqSeriesKnowledgeBaseName' $Lock.knowledgeBases.nasa }
    if ($Cfg.FabricMode -ne 'none') {
        $target = Get-CapacityTarget
        if ($target) { & $set 'fabricIq.capacityName' $target.Name }
        & $set 'fabricIq.workspaceId' $DotEnv['FABRIC_WORKSPACE_ID']
        & $set 'fabricIq.ontologyId' $DotEnv['FABRIC_ONTOLOGY_ID']
        & $set 'fabricIq.ontologyMcpUrl' $DotEnv['FABRIC_ONTOLOGY_MCP_URL']
    }
    $ids | ConvertTo-Json -Depth 20 | Set-Content -Path $IdsFile -Encoding utf8NoBOM
    Write-Note "recorded outputs in $(Split-Path -Leaf $IdsFile)"
}

function Get-MissingFabricSettings {
    if ($Cfg.FabricMode -eq 'none') { return @() }
    $dotenv = Read-DotEnv (Join-Path $DeepDive '.env')
    @($Lock.fabric.requiredSettings | Where-Object { -not $dotenv[$_] })
}

# The sample's post-provision hook carries on after a failed script and only prints its traceback, so read the failed scripts
# from the output. A failure caused by the ontology tenant setting is final, because only an administrator can fix it. A toolbox
# step that Foundry rejects with a 404 ("Project not found" or "Subdomain does not map to a resource") is retried like any other
# step but reported on its own: a new project's data plane became reachable about half an hour after the project was created, so
# the last pass of a long deployment usually clears it and an early pass does not. Anything else is worth another pass because
# every step is idempotent.
function Get-FailedHookScript([string[]]$Lines) {
    $failed = [System.Collections.Generic.List[object]]::new()
    for ($i = 0; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i] -notmatch '^Traceback \(most recent call last\):') { continue }
        $j = $i + 1
        $script = ''
        while ($j -lt $Lines.Count -and $Lines[$j] -match '^\s') {
            if (-not $script -and $Lines[$j] -match 'infra[\\/]([\w\-]+\.py)') { $script = $Matches[1] }
            $j++
        }
        if ($script) {
            # The exception line plus its own Code:/Message: lines, never the next script's output.
            $detail = ''
            if ($j -lt $Lines.Count) {
                $detail = $Lines[$j]
                for ($k = $j + 1; $k -lt [Math]::Min($j + 3, $Lines.Count) -and $Lines[$k] -match '^(Code|Message):'; $k++) { $detail += ' ' + $Lines[$k] }
            }
            $kind = ''
            if ($detail -match 'FeatureNotAvailable|The feature is not available|FABRIC_ONTOLOGY_ID is required') { $kind = 'tenant' }
            elseif ($script -eq 'create-toolbox-foundryiq.py' -and $detail -match 'Project not found|Subdomain does not map to a resource') { $kind = 'toolbox' }
            $failed.Add([pscustomobject]@{ Script = $script; Kind = $kind; Final = ($kind -eq 'tenant') })
        }
        $i = [Math]::Max($i, $j - 1)
    }
    $failed.ToArray()
}

# Decide what to do after one provisioning pass: stop (done, final, or no progress) or run another pass.
function Get-PassVerdict([string[]]$Lines, [string[]]$Missing, [string]$Previous) {
    $found = @(Get-FailedHookScript $Lines)
    $retry = @($found | Where-Object { -not $_.Final } | ForEach-Object { $_.Script } | Sort-Object -Unique)
    $blocked = @($found | Where-Object { $_.Kind -eq 'toolbox' } | ForEach-Object { $_.Script } | Sort-Object -Unique)
    # The toolbox waits for Foundry, not for anything an administrator can change, so it cannot keep a tenant-setting stop from being final.
    $others = @($retry | Where-Object { $_ -notin $blocked })
    $signature = (@($Missing) + $retry) -join ','
    if ($Missing.Count -eq 0 -and $retry.Count -eq 0) { return [pscustomobject]@{ Done = $true; Reason = ''; Retry = @(); Blocked = $blocked; Signature = $signature } }
    if ($Missing.Count -gt 0 -and $others.Count -eq 0 -and (($Lines -join "`n") -match 'FeatureNotAvailable|The feature is not available')) {
        return [pscustomobject]@{ Done = $true; Reason = 'FeatureNotAvailable'; Retry = @(); Blocked = $blocked; Signature = $signature }
    }
    if ($signature -eq $Previous) { return [pscustomobject]@{ Done = $true; Reason = 'NoProgress'; Retry = $retry; Blocked = $blocked; Signature = $signature } }
    [pscustomobject]@{ Done = $false; Reason = ''; Retry = $retry; Blocked = $blocked; Signature = $signature }
}

function Invoke-Provision {
    $env:UV_PYTHON = Resolve-PythonRequest
    $env:PYTHONUTF8 = '1'
    $env:AZD_SKIP_UPDATE_CHECK = 'true'
    $passes = 4
    $previous = ''
    $unfinished = @()
    Push-Location $DeepDive
    try {
        for ($pass = 1; $pass -le $passes; $pass++) {
            if ($pass -gt 1) {
                Write-Host "`nNot everything finished (unfinished: $($unfinished -join ', ')). Retrying the sample's idempotent steps (pass $pass of $passes)." -ForegroundColor Yellow
                Write-Note 'A step can fail right after it creates its item, or before a new Foundry project is visible; the next pass continues from what exists.'
            }
            $captured = [System.Collections.Generic.List[string]]::new()
            & azd provision -e $Cfg.EnvName --no-prompt 2>&1 | ForEach-Object { $captured.Add("$_"); Write-Host $_ }
            if ($LASTEXITCODE -ne 0) { throw "azd provision failed (exit $LASTEXITCODE). Fix the error above and re-run -Action Deploy; every step is idempotent." }
            # A clean exit proves nothing, because the hook carries on after a failed script: read its failures and check the Fabric identifiers.
            $missing = @(Get-MissingFabricSettings)
            $verdict = Get-PassVerdict $captured.ToArray() $missing $previous
            $result = [pscustomobject]@{ Missing = $missing; Failed = @($verdict.Retry | Where-Object { $_ -notin $verdict.Blocked }); Blocked = @($verdict.Blocked); Reason = $verdict.Reason }
            if ($verdict.Done) { return $result }
            $previous = $verdict.Signature
            $unfinished = @($missing) + @($verdict.Retry)
        }
        $result.Reason = 'Exhausted'
        return $result
    } finally { Pop-Location }
}

function Write-DeployWarning($Result) {
    if ($Result.Missing.Count -gt 0) {
        Write-Host "`nFabric IQ is only partly deployed. Missing identifiers: $($Result.Missing -join ', ')" -ForegroundColor Yellow
        switch ($Result.Reason) {
            'FeatureNotAvailable' {
                Write-Host '  Microsoft Fabric refused to create an item with "FeatureNotAvailable", which Fabric marks as not retriable.' -ForegroundColor Yellow
                Write-Host '  For the ontology this most likely means a tenant setting is off. Ask a Fabric administrator to open Tenant settings in the' -ForegroundColor Yellow
                Write-Host '  Fabric admin portal and enable "Users can create ontology (preview) items" (and confirm "Users can create Fabric items" is on).' -ForegroundColor Yellow
                Write-Host '  A change can take up to 15 minutes: run -Action Check -ProbeFabricIQ until it passes, then re-run -Action Deploy, which continues' -ForegroundColor Yellow
                Write-Host '  from the lakehouse and tables that already exist. The data agent is built from the ontology, so it follows; answering questions' -ForegroundColor Yellow
                Write-Host '  also needs "Users can use Copilot and other features powered by Azure OpenAI".' -ForegroundColor Yellow
            }
            'NoProgress' { Write-Host '  Two passes in a row created nothing new. Read the Fabric step output above, then re-run -Action Deploy.' -ForegroundColor Yellow }
            default { Write-Host '  Four passes did not complete the Fabric items. Read the Fabric step output above, then re-run -Action Deploy.' -ForegroundColor Yellow }
        }
    }
    if ($Result.Failed.Count -gt 0) {
        Write-Host "`nThese steps of the sample's post-provision hook still failed after the last pass: $($Result.Failed -join ', ')." -ForegroundColor Yellow
        Write-Host '  Read the traceback above them, fix the cause, then re-run -Action Deploy: every step is idempotent.' -ForegroundColor Yellow
    }
    if ($Result.Blocked.Count -gt 0) {
        Write-Host "`nThe sample's toolbox step still failed after the last pass: Foundry answered 404 (`"Project not found`" or `"Subdomain does not map to a resource`") for the toolbox." -ForegroundColor Yellow
        Write-Host '  The project exists, but Foundry has not made its data plane reachable yet. On redeploys after a teardown this cleared about half an hour' -ForegroundColor Yellow
        Write-Host '  after the project was created. Only hosted agents use the toolbox and this pattern does not deploy them, so the demo is unaffected.' -ForegroundColor Yellow
        Write-Host '  Re-run -Action Deploy later: it creates the toolbox version and sets it as the default once Foundry accepts it.' -ForegroundColor Yellow
    }
}

function Invoke-Deploy {
    $started = Get-Date
    Write-Step '1/8 Preflight'
    if (-not (Invoke-Check)) { throw 'Preflight failed. Fix the FAIL rows above, then re-run -Action Deploy.' }

    Write-Step '2/8 Fetch the pinned sample sources'
    Sync-Source 'iqdeepdive'
    if ($Cfg.SeedIqSeries) { Sync-Source 'iq-series' }

    Write-Step '3/8 Prepare the Python environment'
    Initialize-UvProject $DeepDive

    $null = Get-Identity
    if ($Cfg.FabricMode -eq 'existing') {
        Write-Step '4/8 Make sure the Fabric capacity is running and has a workspace'
        Set-CapacityState 'resume'
        $script:FabricWorkspaceId = Initialize-FabricWorkspace
        # Identifiers the sample recorded for another workspace's items must not satisfy this workspace's completeness check.
        if ((Read-DotEnv (Join-Path $DeepDive '.env'))['FABRIC_WORKSPACE_ID'] -ne $script:FabricWorkspaceId) { Clear-StaleFabricIdentifiers }
        # Microsoft's template writes empty FABRIC_CAPACITY_ID and FABRIC_TENANT_ID values back into the azd
        # environment when it does not create a capacity, so hand the sample a workspace and a tenant through its .env.
        Merge-DotEnv (Join-Path $DeepDive '.env') ([ordered]@{ FABRIC_TENANT_ID = $Cfg.TenantId; FABRIC_WORKSPACE_ID = $script:FabricWorkspaceId })
        # Learn in seconds, not after the long step, whether Fabric will create the IQ items here.
        Write-Note 'Checking that Fabric will create IQ items here: a throwaway ontology and data agent are created and deleted.'
        $script:Results.Clear()
        $iq = Test-FabricIq $script:FabricWorkspaceId $(if ($RequireFabricIQ) { 'FAIL' } else { 'WARN' })
        Show-Results
        Assert-FabricIqAvailable $iq
    } else {
        Write-Step '4/8 Fabric capacity'
        Write-Note $(if ($Cfg.FabricMode -eq 'create') { 'the template creates the capacity during provisioning' } else { 'skipped' })
        if ($RequireFabricIQ) { Write-Note 'There is no workspace to probe before provisioning, so a missing Fabric IQ item is reported after it, with exit code 2.' }
    }

    Write-Step '5/8 Configure the azd environment'
    Set-AzdEnvironment

    Write-Step '6/8 Provision (Azure resources, knowledge bases and Fabric items). This is the long step.'
    $provision = Invoke-Provision

    $values = Get-AzdValues
    if ($Cfg.SeedIqSeries) {
        Write-Step '7/8 Seed the IQ Series sample (NASA Earth at Night knowledge base) and write cookbook settings'
        Invoke-IqSeriesSeed $values
        Write-CookbookSettings $values
    } else {
        Write-Step '7/8 IQ Series seeding skipped'
    }

    Write-Step '8/8 Record outputs'
    Update-IdsFile $values (Read-DotEnv (Join-Path $DeepDive '.env'))

    $withWarnings = $provision.Missing.Count -gt 0 -or $provision.Failed.Count -gt 0 -or $provision.Blocked.Count -gt 0
    Write-Host ("`nDeployed in {0:n0} minutes{1}." -f ((Get-Date) - $started).TotalMinutes, $(if ($withWarnings) { ' with warnings' } else { '' })) -ForegroundColor $(if ($withWarnings) { 'Yellow' } else { 'Green' })
    Write-Host "  Foundry project : $($values['FOUNDRY_PROJECT_ENDPOINT'])"
    Write-Host "  Search service  : $($values['AZURE_AI_SEARCH_SERVICE_ENDPOINT'])"
    Write-Host "  Settings        : $(Join-Path $DeepDive '.env')"
    if ($withWarnings) { Write-DeployWarning $provision }
    if ($Cfg.FabricMode -ne 'none') { Write-Host 'The Fabric capacity is running and billing. Run -Action Pause when you are finished.' -ForegroundColor Yellow }
    Write-Host 'Next: ./scripts/live/live-demo.ps1 -Action Test'
    if ($withWarnings) { exit 2 }
}

# ----------------------------------------------------------------------------------------------
# Test, Teardown, Plan
# ----------------------------------------------------------------------------------------------
function Invoke-Test {
    $python = Get-VenvPython $DeepDive
    if (-not (Test-Path $python)) { throw 'The sample environment is missing. Run -Action Deploy first.' }
    $null = Get-Identity
    if ($Cfg.FabricMode -ne 'none' -and $Only -in 'all', 'fabric') {
        $target = Get-CapacityTarget
        if ($target) {
            $state = (Get-ArmCapacity $target).Body.properties.state
            Write-Note "Fabric capacity '$($target.Name)' is $state"
            if ($state -ne 'Active') {
                Write-Host $(if ($RequireFabricIQ) { 'The Fabric capacity is not running, so the Fabric IQ checks cannot run and will fail because -RequireFabricIQ is set. Run -Action Resume first.' }
                             else { 'The Fabric capacity is not running, so the Fabric IQ checks will be skipped. Run -Action Resume to include them.' }) -ForegroundColor Yellow
            }
        }
    }
    New-Item -ItemType Directory -Force -Path $Work | Out-Null
    $report = Join-Path $Work 'smoke-test-report.json'
    $env:PYTHONUTF8 = '1'
    $smoke = @('--env-file', (Join-Path $DeepDive '.env'), '--only', $Only, '--json-out', $report)
    if ($RequireFabricIQ) { $smoke += '--require-fabric-iq' }
    if ($RequireWorkIQ) { $smoke += '--require-work-iq' }
    if ($RequireWebIQ) { $smoke += '--require-web-iq' }
    & $python (Join-Path $PSScriptRoot 'smoke_test.py') @smoke
    if ($LASTEXITCODE -ne 0) { throw "The live smoke test reported failures (exit $LASTEXITCODE). Report: $report" }
    Write-Host "`nSmoke test report: $report" -ForegroundColor Green
}

# ----------------------------------------------------------------------------------------------
# Work IQ, Web IQ and the live app
# ----------------------------------------------------------------------------------------------
function Get-SamplePython {
    $python = Get-VenvPython $DeepDive
    if (-not (Test-Path $python)) { throw 'The sample environment is missing. Run -Action Deploy first.' }
    $python
}

function Get-WebIqAccountName {
    # Account names are global; a hash of the subscription keeps the name stable for you and unlikely to collide.
    $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($Cfg.SubscriptionId))).Substring(0, 10).ToLowerInvariant()
    "webiq$hash"
}

function Invoke-WorkIqSetup {
    $python = Get-SamplePython
    $null = Get-Identity
    $envFile = Join-Path $DeepDive '.env'
    $missing = @('AZURE_TENANT_ID', 'SEARCH_SERVICE_PRINCIPAL_ID', 'AZURE_AI_SEARCH_SERVICE_NAME') | Where-Object { -not (Read-DotEnv $envFile)[$_] }
    if ($missing) { throw "The sample settings lack $($missing -join ', '). Run -Action Deploy first." }
    Write-Step 'Create or reuse the Work IQ Microsoft Entra app'
    Write-Note "runs the sample's own infra/create-workiq-entra.py as you (azd); it needs the Global Administrator or Cloud Application Administrator role"
    # The script tries the Azure CLI first, and the ambient az login may belong to another tenant, so give it an empty Azure CLI profile.
    $profileDir = Join-Path ([IO.Path]::GetTempPath()) ('iq-showcase-az-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $profileDir | Out-Null
    $env:AZURE_CONFIG_DIR = $profileDir
    $env:PYTHONUTF8 = '1'
    Push-Location $DeepDive
    try {
        & $python 'infra/create-workiq-entra.py' --apply 2>&1 | ForEach-Object { Write-Note ([string]$_) }
        if ($LASTEXITCODE -ne 0) {
            throw 'create-workiq-entra.py failed (see above). The identity needs the Cloud Application Administrator role, or the Graph permissions Application.ReadWrite.All, DelegatedPermissionGrant.ReadWrite.All and Directory.Read.All.'
        }
    } finally {
        Pop-Location
        Remove-Item Env:AZURE_CONFIG_DIR -ErrorAction SilentlyContinue
        Remove-Item -Recurse -Force $profileDir -ErrorAction SilentlyContinue
    }
    $appId = (Read-DotEnv $envFile)['WORK_IQ_SEARCH_ENTRA_APP_ID']
    if (-not $appId) { throw 'The setup finished, but WORK_IQ_SEARCH_ENTRA_APP_ID is not in the sample settings.' }
    Write-Host "`nWork IQ app ready ($(Hide-Id $appId)); tenant-wide consent for WorkIQAgent.Ask is in place." -ForegroundColor Green
    Write-Host 'Next: ./scripts/live/live-demo.ps1 -Action SignIn'
    Write-Host 'Work IQ is billed per use. Before it answers, a Global Administrator must also set up usage-based billing: see docs/13-live-deployment.md, section Work IQ.' -ForegroundColor Yellow
}

function Invoke-SignIn {
    $python = Get-SamplePython
    $env:PYTHONUTF8 = '1'
    $arguments = @((Join-Path $PSScriptRoot 'workiq_auth.py'), '--env-file', (Join-Path $DeepDive '.env'))
    if ($DeviceCode) { $arguments += '--device-code' }
    & $python @arguments
    if ($LASTEXITCODE -ne 0) { throw "The Work IQ sign-in did not complete (exit $LASTEXITCODE)." }
}

function Invoke-WebIqSetup {
    $null = Get-Identity
    $sub, $group, $name = $Cfg.SubscriptionId, $Cfg.ResourceGroup, (Get-WebIqAccountName)
    Write-Step 'Check the resource group'
    $rg = Invoke-Api "$ArmBase/subscriptions/$sub/resourcegroups/$group`?api-version=2021-04-01" $ArmScope
    if ($rg.Status -ne 200) { throw "Resource group '$group' was not found (HTTP $($rg.Status)). Run -Action Deploy first." }

    Write-Step 'Register the Microsoft.WebIQ resource provider'
    $providerUri = "$ArmBase/subscriptions/$sub/providers/Microsoft.WebIQ"
    $state = (Invoke-Api "$providerUri`?api-version=2021-04-01" $ArmScope).Body.registrationState
    if ($state -ne 'Registered') {
        $null = Invoke-Api "$providerUri/register?api-version=2021-04-01" $ArmScope 'POST'
        for ($i = 0; $i -lt 36 -and $state -ne 'Registered'; $i++) {
            Start-Sleep -Seconds 5
            $state = (Invoke-Api "$providerUri`?api-version=2021-04-01" $ArmScope).Body.registrationState
        }
    }
    if ($state -ne 'Registered') { throw "The Microsoft.WebIQ provider is '$state' after three minutes. Run this action again." }
    Write-Note 'provider registered'

    Write-Step "Create the Web IQ account '$name'"
    $uri = "$ArmBase/subscriptions/$sub/resourceGroups/$group/providers/Microsoft.WebIQ/accounts/$name`?api-version=$WebIqApi"
    $account = Invoke-Api $uri $ArmScope
    if ($account.Status -eq 200) {
        Write-Note 'the account already exists'
    } else {
        $put = Invoke-Api $uri $ArmScope 'PUT' @{ location = 'global'; kind = 'WebIQ.Grounding'; sku = @{ name = 'G3' }; properties = @{ statisticsEnabled = $false } }
        if ($put.Status -notin 200, 201, 202) {
            $text = Get-ErrorText $put
            if ($text -match '(?i)not (been )?enabled|isn.t enabled|not allowed|feature') {
                throw "Web IQ is not enabled for this subscription (HTTP $($put.Status)): $text`nWeb IQ must be enabled for a subscription before an account can be created, and it needs a paid subscription (Azure credits do not work). Ask your Microsoft account representative to enable it, then run this action again."
            }
            throw "Creating the Web IQ account failed (HTTP $($put.Status)): $text"
        }
        for ($i = 0; $i -lt 36; $i++) {
            $account = Invoke-Api $uri $ArmScope
            $provisioning = if ($account.Status -eq 200 -and $account.Body.PSObject.Properties['properties']) { $account.Body.properties.provisioningState } else { '' }
            if ($provisioning -in 'Succeeded', 'Failed', 'Canceled') { break }
            Start-Sleep -Seconds 5
        }
        if ($account.Status -ne 200 -or ($provisioning -and $provisioning -ne 'Succeeded')) { throw "The Web IQ account did not reach Succeeded (state: $provisioning)." }
        Write-Note 'account created'
    }
    Write-Host "`nWeb IQ account '$name' is ready in resource group '$group'." -ForegroundColor Green
    Write-Host 'Two steps remain, both in the Web IQ Developer Portal (they have no API):'
    Write-Host '  1. Sign in at https://webiq.microsoft.ai/ and connect the account by its resource ID (copy it from the Azure portal: the account > Properties).'
    Write-Host '  2. In Profile Management > Authentication, create an API key, then run: ./scripts/live/live-demo.ps1 -Action WebIqKey'
    if ($ShowIds) { Write-Host "Resource ID: /subscriptions/$sub/resourceGroups/$group/providers/Microsoft.WebIQ/accounts/$name" }
}

function Invoke-WebIqKey {
    $key = $env:WEB_IQ_KEY
    if (-not $key) {
        $secure = Read-Host 'Paste the Web IQ API key (the input is hidden)' -AsSecureString
        $key = [System.Net.NetworkCredential]::new('', $secure).Password
    }
    $key = $key.Trim()
    if (-not $key) { throw 'No key was entered.' }
    Write-Step 'Check the key with one Web IQ search'
    $request = @{
        Uri = 'https://api.microsoft.ai/v3/search/web'; Method = 'POST'; SkipHttpErrorCheck = $true; StatusCodeVariable = 'status'
        Headers = @{ 'x-apikey' = $key }; ContentType = 'application/json'
        Body = (@{ query = 'Microsoft Foundry IQ'; maxResults = 1; contentFormat = 'passage'; maxLength = 200 } | ConvertTo-Json -Compress)
    }
    $status = 0
    $response = Invoke-RestMethod @request
    if ($status -ne 200) {
        $detail = if ($response -and $response.PSObject.Properties['userMessage']) { $response.userMessage } else { 'no details' }
        throw "Web IQ answered HTTP $status for this key ($detail). The key was not saved. Check that it is current and that its profile may call Web IQ."
    }
    $count = @($response.webResults).Count
    Merge-DotEnv (Join-Path $DeepDive '.env') ([ordered]@{ WEB_IQ_KEY = $key })
    Write-Host "`nThe key works ($count result) and is saved as WEB_IQ_KEY in the sample's git-ignored .env." -ForegroundColor Green
    Write-Host 'Next: ./scripts/live/live-demo.ps1 -Action Test -Only web'
}

function Invoke-App {
    $python = Get-SamplePython
    $null = Get-Identity
    if ($Cfg.FabricMode -ne 'none') {
        try {
            $target = Get-CapacityTarget
            $state = if ($target) { (Get-ArmCapacity $target).Body.properties.state } else { '' }
            if ($state -and $state -ne 'Active') { Write-Host "The Fabric capacity is $state, so the Fabric IQ lane will not answer. Run -Action Resume first." -ForegroundColor Yellow }
        } catch { Write-Note "could not read the Fabric capacity state: $($_.Exception.Message.Split("`n")[0])" }
    }
    $env:PYTHONUTF8 = '1'
    $arguments = @((Join-Path $Root 'samples/live-app/server.py'), '--env-file', (Join-Path $DeepDive '.env'), '--port', "$Port")
    if (-not $NoBrowser) { $arguments += '--open' }
    & $python @arguments
    if ($LASTEXITCODE -ne 0) { throw "The live app stopped with exit code $LASTEXITCODE." }
}

function Remove-WorkIqApp {
    $envFile = Join-Path $DeepDive '.env'
    $appId = (Read-DotEnv $envFile)['WORK_IQ_SEARCH_ENTRA_APP_ID']
    if (-not $appId) { return }
    Write-Step 'Delete the Work IQ Microsoft Entra app created by -Action WorkIqSetup'
    $app = Invoke-Api "$GraphBase/applications(appId='$appId')?`$select=id,displayName" $GraphScope
    if ($app.Status -eq 200 -and $app.Body.displayName -like 'IQDeepDive-WorkIQ-*') {
        $del = Invoke-Api "$GraphBase/applications/$($app.Body.id)" $GraphScope 'DELETE'
        Write-Note "app '$($app.Body.displayName)' delete returned HTTP $($del.Status)"
    } elseif ($app.Status -eq 404) {
        Write-Note 'the app is already deleted'
    } else {
        Write-Host "Skipped: application $(Hide-Id $appId) was not found by its generated name (HTTP $($app.Status)); delete it in Microsoft Entra if it is yours." -ForegroundColor Yellow
        return
    }
    Remove-DotEnvKeys $envFile @('WORK_IQ_SEARCH_ENTRA_APP_ID', 'WORK_IQ_SEARCH_ENTRA_TENANT_ID', 'WORK_IQ_SEARCH_FEDERATED_CREDENTIAL_ID')
    Remove-Item $WorkIqSignInRecord -ErrorAction SilentlyContinue
}

function Invoke-Teardown {
    if (-not (Test-Path $DeepDive)) { throw 'Nothing to tear down: the sample sources have not been fetched.' }
    $null = Get-Identity
    Write-Host "This permanently deletes everything in azd environment '$($Cfg.EnvName)': resource group '$($Cfg.ResourceGroup)' (purged, with the Web IQ account in it), the Fabric workspace the sample created and the Work IQ Microsoft Entra app that -Action WorkIqSetup created." -ForegroundColor Yellow
    if (-not $Force) {
        $answer = Read-Host "Type the environment name '$($Cfg.EnvName)' to continue"
        if ($answer -ne $Cfg.EnvName) { throw 'Cancelled.' }
    }

    $dotenv = Read-DotEnv (Join-Path $DeepDive '.env')
    if ($Cfg.FabricMode -ne 'none' -and $dotenv['FABRIC_WORKSPACE_ID']) {
        Write-Step 'Delete the Fabric workspace created by the sample'
        $ws = Invoke-Api "$FabricBase/workspaces/$($dotenv['FABRIC_WORKSPACE_ID'])" $FabricScope
        $expected = if ($dotenv['FABRIC_WORKSPACE_NAME']) { $dotenv['FABRIC_WORKSPACE_NAME'] } else { $Lock.fabric.workspaceName }
        if ($ws.Status -eq 200 -and $ws.Body.displayName -eq $expected) {
            $del = Invoke-Api "$FabricBase/workspaces/$($dotenv['FABRIC_WORKSPACE_ID'])" $FabricScope 'DELETE'
            Write-Note "workspace '$expected' delete returned HTTP $($del.Status)"
            if ($del.Status -in 200, 204) { Clear-StaleFabricIdentifiers }
        } elseif ($ws.Status -eq 404) {
            Write-Note 'workspace already deleted'
            Clear-StaleFabricIdentifiers
        } else {
            Write-Host "Skipped: workspace $(Hide-Id $dotenv['FABRIC_WORKSPACE_ID']) is not named '$expected' (HTTP $($ws.Status)); delete it in the Fabric portal if it is yours." -ForegroundColor Yellow
        }
    }

    Remove-WorkIqApp

    Write-Step 'Delete the Azure resources (azd down --purge)'
    $env:AZD_SKIP_UPDATE_CHECK = 'true'
    Push-Location $DeepDive
    try {
        & azd down -e $Cfg.EnvName --force --purge --no-prompt
        if ($LASTEXITCODE -ne 0) { throw "azd down failed (exit $LASTEXITCODE)." }
    } finally { Pop-Location }

    if ($Cfg.FabricMode -eq 'existing') {
        Write-Step 'Suspend the existing Fabric capacity'
        Set-CapacityState 'suspend'
    }
    Write-Host "`nTeardown complete. Local files under .upstream and the azd environment folder remain; delete .upstream to reclaim disk space." -ForegroundColor Green
}

function Show-Plan {
    $values = Get-AzdSettings -ForPlan
    Write-Host 'Microsoft IQ showcase: live demo plan (no network calls were made)' -ForegroundColor Cyan
    Write-Host ''
    Write-Host '  Target'
    Write-Host "    tenant           $(Hide-Id $Cfg.TenantId)"
    Write-Host "    subscription     $(Hide-Id $Cfg.SubscriptionId)"
    Write-Host "    location         $($Cfg.Location)"
    Write-Host "    resource group   $($Cfg.ResourceGroup)"
    Write-Host "    azd environment  $($Cfg.EnvName)"
    Write-Host '  Sources (pinned)'
    foreach ($name in $Lock.sources.PSObject.Properties.Name) {
        Write-Host ("    {0,-12} {1}  {2}" -f $name, $Lock.sources.$name.commit.Substring(0, 10), $Lock.sources.$name.url)
    }
    Write-Host '  azd settings that Deploy applies'
    foreach ($entry in $values.GetEnumerator()) { Write-Host ("    {0,-26} {1}" -f $entry.Key, (Hide-Id ([string]$entry.Value))) }
    Write-Host '  Options'
    Write-Host "    Search SKU       $($Cfg.SearchSku)"
    Write-Host "    Fabric           $($Cfg.FabricMode)$(if ($Cfg.FabricMode -eq 'existing') { " ($($Cfg.FabricCapacity))" })"
    Write-Host "    IQ Series seed   $($Cfg.SeedIqSeries)"
    Write-Host "    Fabric IQ        $(if ($RequireFabricIQ) { 'required (-RequireFabricIQ)' } else { 'optional' })"
    Write-Host "    Python request   $(Resolve-PythonRequest)"
    Write-Host '  Steps'
    @('Preflight (read-only)', 'Fetch pinned sources into .upstream', 'Prepare the Python environment (uv)',
        'Make sure the Fabric capacity is running and has a workspace (Fabric only)', 'Configure the azd environment',
        'azd provision (Azure resources, knowledge bases, Fabric items)',
        'Seed the IQ Series sample and write cookbook settings', 'Record outputs in the identifiers file') | ForEach-Object -Begin { $i = 1 } -Process { Write-Host ("    {0}. {1}" -f $i++, $_) }
    Write-Host '  Then, optionally (each is its own action)'
    @('-Action Test            run the live smoke test', '-Action App             open the live app, one question to all four IQs',
        '-Action WorkIqSetup     create the Work IQ Microsoft Entra app (Global Administrator)', '-Action SignIn          sign in to Work IQ once',
        '-Action WebIqSetup      create the Web IQ account (needs a paid subscription Web IQ is enabled for)',
        '-Action WebIqKey        save a Web IQ API key') | ForEach-Object { Write-Host "    $_" }
}

# ----------------------------------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------------------------------
$Cfg = $null
try {
    $Cfg = Read-Config
    switch ($Action) {
        'Plan'     { Show-Plan }
        'Check'    { if (-not (Invoke-Check)) { exit 1 } }
        'Deploy'   { Invoke-Deploy }
        'Test'     { Invoke-Test }
        'App'      { Invoke-App }
        'WorkIqSetup' { Invoke-WorkIqSetup }
        'SignIn'   { Invoke-SignIn }
        'WebIqSetup' { Invoke-WebIqSetup }
        'WebIqKey' { Invoke-WebIqKey }
        'Pause'    { $null = Get-Identity; Set-CapacityState 'suspend' }
        'Resume'   { $null = Get-Identity; Set-CapacityState 'resume' }
        'Teardown' { Invoke-Teardown }
    }
} catch {
    [Console]::Error.WriteLine("ERROR: $($_.Exception.Message)")
    if ($PSBoundParameters.ContainsKey('Verbose')) { [Console]::Error.WriteLine($_.ScriptStackTrace) }
    exit 1
}
