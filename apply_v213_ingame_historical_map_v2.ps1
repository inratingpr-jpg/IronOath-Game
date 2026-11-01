$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Log = Join-Path $ScriptDir 'PATCH_LOG.txt'
"IronOath V213 In-game Historical Map Patch V2`r`n$(Get-Date -Format s)`r`n" | Set-Content -Path $Log -Encoding UTF8
function Log([string]$m,[string]$c='Gray'){ Add-Content -Path $Log -Value $m -Encoding UTF8; Write-Host $m -ForegroundColor $c }
function Fail([string]$m){ Log "ERROR: $m" 'Red'; exit 1 }
function CountMatches([string]$text,[string]$pattern){ return [regex]::Matches($text,$pattern,[Text.RegularExpressions.RegexOptions]::Singleline).Count }

# Locate the real project root. Works when ZIP contents were extracted into the project root
# or into one extra subfolder inside it.
$Root = $null
$candidates = New-Object System.Collections.Generic.List[string]
$candidates.Add($ScriptDir)
try { $candidates.Add((Split-Path $ScriptDir -Parent)) } catch {}
foreach($c in $candidates){
  if($c -and (Test-Path (Join-Path $c '08_WebPreview\index.html')) -and (Test-Path (Join-Path $c '08_WebPreview\webgl_game.js'))){ $Root=$c; break }
}
if(!$Root){
  $found = Get-ChildItem -Path $ScriptDir -Filter index.html -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -match '[\\/]08_WebPreview[\\/]index\.html$' } | Select-Object -First 1
  if($found){ $Root = Split-Path (Split-Path $found.FullName -Parent) -Parent }
}
if(!$Root){ Fail "Project root not found. Need 08_WebPreview\index.html and 08_WebPreview\webgl_game.js." }
$Web = Join-Path $Root '08_WebPreview'
$Index = Join-Path $Web 'index.html'
$Js = Join-Path $Web 'webgl_game.js'
$Hist = Join-Path $Web 'map_historical_v212_9_1.png'
Log "Project root: $Root" 'Cyan'

# Copy historical map into the actual WebPreview if needed.
if(!(Test-Path $Hist)){
  $sources = @(
    (Join-Path $ScriptDir '08_WebPreview\map_historical_v212_9_1.png'),
    (Join-Path $ScriptDir 'map_historical_v212_9_1.png')
  )
  $src = $sources | Where-Object { Test-Path $_ } | Select-Object -First 1
  if(!$src){ Fail 'Historical map PNG is missing from the patch.' }
  Copy-Item $src $Hist -Force
  Log "Copied historical map -> $Hist" 'Green'
}else{ Log 'Historical map PNG already present.' 'DarkGray' }

$utf8 = New-Object System.Text.UTF8Encoding($false)
$indexText = [IO.File]::ReadAllText($Index)
$jsText = [IO.File]::ReadAllText($Js)

# Quick compatibility checks before touching anything.
if($indexText -notmatch 'id\s*=\s*["'']toggleMapMode["'']'){ Fail 'toggleMapMode button not found in index.html.' }
if($jsText -notmatch 'map_concept\.png' -or $jsText -notmatch 'map_exact\.png' -or $jsText -notmatch 'function\s+drawMap\s*\('){ Fail 'Current webgl_game.js map system was not recognized.' }

$already = ($indexText -match 'id\s*=\s*["'']historicalMapMode["'']') -and ($jsText -match 'map_historical_v212_9_1\.png') -and ($jsText -match 'IRONOATH_HIST_MAP_PATCH_V2')
if($already){ Log 'Patch V2 is already applied. Nothing to change.' 'Green'; exit 0 }

$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
Copy-Item $Index "$Index.bak_before_histmap_v2_$stamp" -Force
Copy-Item $Js "$Js.bak_before_histmap_v2_$stamp" -Force
Log "Backups created: $stamp" 'DarkGray'

# ---------- index.html ----------
if($indexText -notmatch 'id\s*=\s*["'']historicalMapMode["'']'){
  $pat = '(<button\b[^>]*\bid\s*=\s*["'']toggleMapMode["''][^>]*>.*?</button>)'
  if((CountMatches $indexText $pat) -lt 1){ Fail 'Could not insert HIST/COMPARE buttons.' }
  $buttons = '<button id="historicalMapMode">ИСТОРИЧЕСКАЯ [H]</button><button id="compareMapMode">СВЕРКА [C]</button>$1'
  $indexText = [regex]::Replace($indexText,$pat,$buttons,[Text.RegularExpressions.RegexOptions]::Singleline)
  Log 'index.html: HIST and COMPARE buttons inserted.' 'Green'
}
# Hint replacement is optional: do not fail if wording differs.
$indexText = $indexText -replace 'T:\s*MASTER/TECH\s*·\s*M/Esc:\s*закрыть','H: HIST · C: СВЕРКА · T: MASTER/TECH · M/Esc: закрыть'

# ---------- webgl_game.js ----------
# Loader
if($jsText -notmatch 'map_historical_v212_9_1\.png'){
  $pat = 'const\s+exactImg\s*=\s*new\s+Image\(\)\s*;\s*exactImg\.src\s*=\s*["'']map_exact\.png["'']\s*;'
  if((CountMatches $jsText $pat) -lt 1){ Fail 'Could not find exactImg loader.' }
  $rep = '$0' + "`r`nconst historicalImg=new Image(); historicalImg.src=\"map_historical_v212_9_1.png\";"
  $jsText = [regex]::Replace($jsText,$pat,$rep,[Text.RegularExpressions.RegexOptions]::Singleline)
  Log 'webgl_game.js: historical image loader inserted.' 'Green'
}

# Default map mode
$patUI = 'const\s+UI\s*=\s*\{\s*mapMode\s*:\s*["''](?:master|tech|historical|compare)["'']\s*\}\s*;'
if((CountMatches $jsText $patUI) -ge 1){ $jsText=[regex]::Replace($jsText,$patUI,'const UI={mapMode:"historical"};',1) }
else{ Fail 'Could not find UI.mapMode declaration.' }

# drawMap base selector
$patBase = 'const\s+base\s*=\s*\(\s*UI\.mapMode\s*===\s*["'']master["'']\s*\?\s*conceptImg\s*:\s*exactImg\s*\)\s*;'
if((CountMatches $jsText $patBase) -ge 1){
  $jsText=[regex]::Replace($jsText,$patBase,'const base=UI.mapMode==="historical"?historicalImg:(UI.mapMode==="master"?conceptImg:(UI.mapMode==="tech"?exactImg:null));',1)
}else{ Fail 'Could not patch drawMap base selector.' }

# Base image draw, preserving the existing camera transform.
$patDraw = 'if\s*\(\s*base\.complete\s*\)\s*mctx\.drawImage\(\s*base\s*,\s*0\s*,\s*0\s*,\s*1600\s*,\s*900\s*\)\s*;'
if((CountMatches $jsText $patDraw) -ge 1){
  $drawRep = 'if(UI.mapMode==="compare"){if(conceptImg.complete)mctx.drawImage(conceptImg,0,0,1600,900);if(historicalImg.complete){mctx.save();mctx.globalAlpha=.52;mctx.drawImage(historicalImg,0,0,1600,900);mctx.restore();}}else if(base&&base.complete)mctx.drawImage(base,0,0,1600,900);'
  $jsText=[regex]::Replace($jsText,$patDraw,$drawRep,1)
}else{ Fail 'Could not patch map base draw call.' }

# Map title. Flexible around whitespace but intentionally anchored to MASTER/TECH wording.
$patTitle = 'mctx\.fillText\(\s*UI\.mapMode\s*===\s*["'']master["'']\s*\?\s*["'']КАРТА МИРА · MASTER["'']\s*:\s*["'']КАРТА МИРА · TECH["'']\s*,\s*34\s*,\s*43\s*\)\s*;'
if((CountMatches $jsText $patTitle) -ge 1){
  $titleRep='const mapTitle=UI.mapMode==="historical"?"КАРТА МИРА · ИСТОРИЧЕСКАЯ":(UI.mapMode==="master"?"КАРТА МИРА · MASTER":(UI.mapMode==="tech"?"КАРТА МИРА · TECH":"КАРТА МИРА · СВЕРКА HIST / MASTER"));mctx.fillText(mapTitle,34,43);'
  $jsText=[regex]::Replace($jsText,$patTitle,$titleRep,1)
}else{ Log 'WARNING: map title pattern differs; modes still work, old title may remain.' 'Yellow' }

# Add button handlers after the existing MASTER/TECH handler. Match only that source line.
if($jsText -notmatch 'historicalMapMode.*onclick'){
  $patHandler='(?m)^(\s*document\.getElementById\(["'']toggleMapMode["'']\)\.onclick\s*=.*?;\s*)$'
  if([regex]::Matches($jsText,$patHandler).Count -lt 1){ Fail 'Could not find toggleMapMode onclick handler.' }
  $extra=@'
$1
const histMapBtnV213=document.getElementById("historicalMapMode");if(histMapBtnV213)histMapBtnV213.onclick=()=>{UI.mapMode="historical";if(S.mapOpen)drawMap()};
const compareMapBtnV213=document.getElementById("compareMapMode");if(compareMapBtnV213)compareMapBtnV213.onclick=()=>{UI.mapMode="compare";if(S.mapOpen)drawMap()};
'@
  $jsText=[regex]::Replace($jsText,$patHandler,$extra,1)
  Log 'webgl_game.js: button handlers inserted.' 'Green'
}

# Add independent H/C hotkeys. This is intentionally separate from the existing keydown block,
# so it survives future changes to combat/craft/building hotkeys.
if($jsText -notmatch 'IRONOATH_HIST_MAP_PATCH_V2'){
  $runtime=@'

/* IRONOATH_HIST_MAP_PATCH_V2 */
addEventListener("keydown",function(e){
  if(!S.mapOpen)return;
  if(e.code==="KeyH"){UI.mapMode="historical";drawMap();e.preventDefault();return;}
  if(e.code==="KeyC"){UI.mapMode="compare";drawMap();e.preventDefault();return;}
});
historicalImg.addEventListener("load",()=>{if(typeof S!=="undefined"&&S.mapOpen)drawMap();});
'@
  $jsText += $runtime
  Log 'webgl_game.js: H/C runtime hotkeys inserted.' 'Green'
}

[IO.File]::WriteAllText($Index,$indexText,$utf8)
[IO.File]::WriteAllText($Js,$jsText,$utf8)

# ---------- post-check ----------
$checkI=[IO.File]::ReadAllText($Index); $checkJ=[IO.File]::ReadAllText($Js)
$checks=@(
  @('historicalMapMode', $checkI -match 'historicalMapMode'),
  @('compareMapMode', $checkI -match 'compareMapMode'),
  @('historical PNG loader', $checkJ -match 'map_historical_v212_9_1\.png'),
  @('historical mode', $checkJ -match 'mapMode=\"historical\"'),
  @('compare mode', $checkJ -match 'mapMode=\"compare\"'),
  @('V2 marker', $checkJ -match 'IRONOATH_HIST_MAP_PATCH_V2')
)
foreach($ch in $checks){ if(!$ch[1]){ Fail "Post-check failed: $($ch[0])" } }
Log ''
Log 'SUCCESS: historical map is connected inside the in-game M map.' 'Green'
Log 'M = map | H = historical | C = compare HIST/MASTER | T = MASTER/TECH' 'Yellow'
Log 'Open 08_WebPreview\index.html, press Ctrl+F5, then M.' 'Cyan'
