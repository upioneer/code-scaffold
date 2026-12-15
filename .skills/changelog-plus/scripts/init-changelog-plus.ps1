param (
    [string]$DefaultRoot = 'project_details/changelog',
    [string]$DefaultDisclosure = 'public-safe'
)

$ErrorActionPreference = 'Stop'

$answer = Read-Host "Where should versioned release history live? [$DefaultRoot]"
if (-not $answer) { $answer = $DefaultRoot }

$disc = Read-Host "Repository disclosure tier (public-safe, internal-team, local-ops) [$DefaultDisclosure]"
if (-not $disc) { $disc = $DefaultDisclosure }
if ($disc -notin @('public-safe', 'internal-team', 'local-ops')) {
    throw "Invalid disclosure tier '$disc'. Must be public-safe, internal-team, or local-ops."
}

if (-not (Test-Path $DefaultRoot)) { New-Item -ItemType Directory -Force -Path $DefaultRoot | Out-Null }
Set-Content -Path (Join-Path $DefaultRoot '.changelog-dir') -Value $answer
Set-Content -Path (Join-Path $DefaultRoot '.changelog-disclosure') -Value $disc

if (-not (Test-Path $answer)) { New-Item -ItemType Directory -Force -Path $answer | Out-Null }

# Seed living Decision Ledger and Operational Page Map templates non-destructively
$templateDir = Join-Path (Split-Path $PSScriptRoot -Parent) 'templates'
$decTarget = Join-Path $answer 'decisions.md'
$mapTarget = Join-Path $answer 'page-map.md'

if ((-not (Test-Path $decTarget)) -and (Test-Path (Join-Path $templateDir 'decisions.template.md'))) {
    Copy-Item (Join-Path $templateDir 'decisions.template.md') $decTarget
    Write-Output "Seeded decision ledger template: $decTarget"
}
if ((-not (Test-Path $mapTarget)) -and (Test-Path (Join-Path $templateDir 'page-map.template.md'))) {
    $tpl = Get-Content (Join-Path $templateDir 'page-map.template.md') -Raw
    $tpl = $tpl -replace '\*\*Disclosure Tier:\*\*\s*`[^`]+`', "**Disclosure Tier:** ``$disc``"
    Set-Content -Path $mapTarget -Value $tpl -NoNewline
    Write-Output "Seeded operational page map template: $mapTarget"
}

Write-Output "Changelog root set to: $answer"
Write-Output "Disclosure tier set to: $disc"
