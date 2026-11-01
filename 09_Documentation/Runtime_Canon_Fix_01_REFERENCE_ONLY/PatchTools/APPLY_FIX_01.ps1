param(
    [string]$ProjectRoot = "."
)

$ErrorActionPreference = "Stop"

function Fail([string]$Message) {
    Write-Host "[IronOath FIX_01] ERROR: $Message" -ForegroundColor Red
    exit 1
}

$root = (Resolve-Path $ProjectRoot).Path
$nameWidget = Join-Path $root "Source\IronOath\Private\IONameWidget.cpp"
$resourceActor = Join-Path $root "Source\IronOath\Private\IOResourceActor.cpp"
$payloadResource = Join-Path $PSScriptRoot "..\Source\IronOath\Private\IOResourceActor.cpp"

if (!(Test-Path $nameWidget)) { Fail "Not found: $nameWidget" }
if (!(Test-Path $resourceActor)) { Fail "Not found: $resourceActor" }
if (!(Test-Path $payloadResource)) { Fail "Patch payload missing: $payloadResource" }

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = Join-Path $root "Backups\V213_RUNTIME_CANON_FIX_01_$stamp"
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
Copy-Item $nameWidget (Join-Path $backupDir "IONameWidget.cpp") -Force
Copy-Item $resourceActor (Join-Path $backupDir "IOResourceActor.cpp") -Force

$text = Get-Content $nameWidget -Raw

$old1 = 'if (UCanvasPanelSlot* Slot=Cast<UCanvasPanelSlot>(CharacterNameBox->Slot))'
$new1 = 'if (UCanvasPanelSlot* CharacterNameSlot=Cast<UCanvasPanelSlot>(CharacterNameBox->Slot))'
$old2 = 'if (UCanvasPanelSlot* Slot=Cast<UCanvasPanelSlot>(GuildNameBox->Slot))'
$new2 = 'if (UCanvasPanelSlot* GuildNameSlot=Cast<UCanvasPanelSlot>(GuildNameBox->Slot))'

if (!$text.Contains($old1)) { Fail "Expected CharacterNameBox Slot line not found. Project version may differ." }
if (!$text.Contains($old2)) { Fail "Expected GuildNameBox Slot line not found. Project version may differ." }

$text = $text.Replace($old1, $new1)
$text = $text.Replace($old2, $new2)

# Replace only the variable uses in the immediately following blocks.
$text = [regex]::Replace(
    $text,
    '(if \(UCanvasPanelSlot\* CharacterNameSlot=Cast<UCanvasPanelSlot>\(CharacterNameBox->Slot\)\)\s*\{[\s\S]*?)(\bSlot->)',
    '${1}CharacterNameSlot->',
    1
)
$text = [regex]::Replace(
    $text,
    '(if \(UCanvasPanelSlot\* GuildNameSlot=Cast<UCanvasPanelSlot>\(GuildNameBox->Slot\)\)\s*\{[\s\S]*?)(\bSlot->)',
    '${1}GuildNameSlot->',
    1
)

Set-Content -Path $nameWidget -Value $text -Encoding UTF8
Copy-Item $payloadResource $resourceActor -Force

Write-Host ""
Write-Host "[IronOath FIX_01] Applied successfully." -ForegroundColor Green
Write-Host "  - IONameWidget.cpp: C4458 Slot shadowing fix"
Write-Host "  - IOResourceActor.cpp: Bronze ore removed, Tin ore enabled"
Write-Host "  - Backup: $backupDir"
Write-Host ""
Write-Host "Next: rebuild IronOathEditor in UE 5.8 / Visual Studio."
