# Windows PowerShell 5.1+; default mode is an offline preview.
[CmdletBinding()]
param(
    [ValidateSet('windows-core','windows-wireguard','windows-1password')]
    [string]$Profile = 'windows-core',
    [ValidateSet('Preview','Validate','Install')]
    [string]$Mode = 'Preview',
    [string[]]$Exclude = @()
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$catalog = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'catalog.json') -Raw | ConvertFrom-Json
$profiles = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'profiles.json') -Raw | ConvertFrom-Json
$ids = @($profiles.profiles.PSObject.Properties[$Profile].Value)
foreach ($id in $Exclude) { if ($id -notin $ids) { throw "Unknown exclusion for profile: $id" } }
$selected = @($ids | Where-Object { $_ -notin $Exclude } | ForEach-Object {
    $key = $_
    $catalogRecords = @($catalog.entries | Where-Object { $_.id -eq $key })
    if ($catalogRecords.Count -ne 1 -or $catalogRecords[0].deployment_method -ne 'winget' -or $catalogRecords[0].winget_id -notmatch '^[A-Za-z0-9][A-Za-z0-9.-]+$') { throw "Invalid catalog record: $key" }
    $catalogRecords[0]
})
if ($selected.Count -eq 0) { Write-Host 'No packages selected.'; return }
$selected | Select-Object id,name,winget_id,official_url | Format-Table -AutoSize
if ($Mode -eq 'Preview') { Write-Host 'PREVIEW ONLY: no package manager invoked.'; return }
if ($env:OS -ne 'Windows_NT') { throw 'Windows is required for this mode.' }
$winget = (Get-Command winget.exe -CommandType Application -ErrorAction Stop).Source
# Preflight all entries before any install. Source agreements may prompt.
foreach ($entry in $selected) {
    Write-Host "`nReview publisher, version, installer URL and hash for $($entry.name) against $($entry.official_url)."
    & $winget show --id $entry.winget_id --exact --source winget
    if ($LASTEXITCODE -ne 0) { throw "Preflight failed: $($entry.winget_id). No installation started." }
}
if ($Mode -eq 'Validate') { Write-Host 'Source resolution complete; publisher approval and installation not tested.'; return }
Write-Warning 'Installs current available versions, not pinned versions. Installer elevation, license and source prompts may occur. No automatic rollback.'
if ((Read-Host 'After reviewing all package metadata, type INSTALL to proceed') -cne 'INSTALL') { Write-Host 'Cancelled.'; return }
foreach ($entry in $selected) {
    Write-Host "`nInstalling $($entry.name)..."
    & $winget install --id $entry.winget_id --exact --source winget --no-upgrade
    if ($LASTEXITCODE -ne 0) { throw "Install stopped at $($entry.winget_id), exit code $LASTEXITCODE. Earlier packages may remain installed. Review WinGet logs before retry." }
}
Write-Host 'Install commands completed. Confirm applications launch and configure accounts manually.'
