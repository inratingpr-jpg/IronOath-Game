from __future__ import annotations
from pathlib import Path
import csv, json, sys

ROOT = Path(__file__).resolve().parents[2]
errors: list[str] = []
warnings: list[str] = []
checks: list[str] = []

def ok(msg: str): checks.append('PASS: ' + msg)
def fail(msg: str): errors.append('FAIL: ' + msg)
def warn(msg: str): warnings.append('WARN: ' + msg)

# Project descriptor
uproject = ROOT / 'IronOath.uproject'
try:
    project = json.loads(uproject.read_text(encoding='utf-8-sig'))
except Exception as e:
    project = {}
    fail(f'IronOath.uproject parse: {e}')
else:
    ok('IronOath.uproject JSON parse')
    if str(project.get('EngineAssociation')) == '5.8': ok('EngineAssociation == 5.8')
    else: fail(f"EngineAssociation is {project.get('EngineAssociation')!r}, expected '5.8'")
    pmap = {p.get('Name'): p for p in project.get('Plugins', []) if isinstance(p, dict)}
    if pmap.get('IronOathAnimationRuntime', {}).get('Enabled') is True:
        ok('IronOathAnimationRuntime enabled in .uproject')
    else:
        fail('IronOathAnimationRuntime missing or disabled in .uproject')

# Installed runtime plugin
plugin_root = ROOT / 'Plugins' / 'IronOathAnimationRuntime'
uplugin = plugin_root / 'IronOathAnimationRuntime.uplugin'
if not plugin_root.is_dir():
    fail('project Plugins/IronOathAnimationRuntime directory missing')
else:
    ok('project Plugins/IronOathAnimationRuntime directory present')
try:
    pd = json.loads(uplugin.read_text(encoding='utf-8-sig'))
except Exception as e:
    fail(f'IronOathAnimationRuntime.uplugin parse: {e}')
else:
    modules = [m.get('Name') for m in pd.get('Modules', []) if isinstance(m, dict)]
    if 'IronOathAnimationRuntime' in modules: ok('runtime .uplugin module declaration')
    else: fail('runtime .uplugin missing IronOathAnimationRuntime module')

source_files = sorted([p for p in plugin_root.rglob('*') if p.suffix.lower() in {'.h', '.cpp'}]) if plugin_root.exists() else []
if len(source_files) == 36: ok('V202 runtime source file count == 36')
else: fail(f'V202 runtime source file count {len(source_files)}, expected 36')

build_cs = plugin_root / 'Source' / 'IronOathAnimationRuntime' / 'IronOathAnimationRuntime.Build.cs'
if build_cs.is_file(): ok('runtime Build.cs present')
else: fail('runtime Build.cs missing')

# Unreal generated header ordering: generated.h must be final #include in UHT headers.
headers = list((ROOT / 'Source').rglob('*.h')) + list(plugin_root.rglob('*.h')) if plugin_root.exists() else list((ROOT/'Source').rglob('*.h'))
for h in headers:
    text = h.read_text(encoding='utf-8-sig', errors='replace')
    if '.generated.h"' not in text:
        continue
    includes = [line.strip() for line in text.splitlines() if line.strip().startswith('#include')]
    gen_positions = [i for i, line in enumerate(includes) if '.generated.h"' in line]
    if not gen_positions:
        fail(f'{h.relative_to(ROOT)}: generated.h include not recognized')
    elif gen_positions[-1] != len(includes)-1:
        fail(f'{h.relative_to(ROOT)}: generated.h is not final include')
if not any('generated.h is not final include' in e for e in errors):
    ok('UHT generated-header include ordering')

# Parse all project JSON and CSV data.
json_count = 0
for p in ROOT.rglob('*.json'):
    try:
        json.loads(p.read_text(encoding='utf-8-sig'))
        json_count += 1
    except Exception as e:
        fail(f'JSON parse {p.relative_to(ROOT)}: {e}')
if not any(e.startswith('FAIL: JSON parse') for e in errors): ok(f'JSON parse all ({json_count})')

csv_count = 0
for p in ROOT.rglob('*.csv'):
    try:
        with p.open('r', encoding='utf-8-sig', newline='') as f:
            list(csv.reader(f))
        csv_count += 1
    except Exception as e:
        fail(f'CSV parse {p.relative_to(ROOT)}: {e}')
if not any(e.startswith('FAIL: CSV parse') for e in errors): ok(f'CSV parse all ({csv_count})')

# Archive hygiene.
nested_zip = [p for p in ROOT.rglob('*.zip')]
if nested_zip: fail('nested ZIP files: ' + ', '.join(str(p.relative_to(ROOT)) for p in nested_zip[:10]))
else: ok('no nested ZIP files')

uassets = list(ROOT.rglob('*.uasset'))
if not uassets: ok('no .uasset files (therefore no fake .uasset)')
else: warn(f'{len(uassets)} .uasset files present; binary authenticity requires UE validation')

umaps = list(ROOT.rglob('*.umap'))
if not umaps: warn('no .umap files: visual world requires real UE import/build before PIE')
else: ok(f'.umap files present ({len(umaps)})')

# Required V213.4 wildlife contracts stay intact.
required = [
    ROOT/'05_World/Wildlife_V213_4/DT_IO_WildlifeBreeding_V213_4.csv',
    ROOT/'05_World/Wildlife_V213_4/DT_IO_AnimalFamilyBehavior_V213_4.csv',
    ROOT/'05_World/Wildlife_V213_4/DT_IO_PredatorPreyRisk_V213_4.csv',
    ROOT/'00_Project/V213_4_BREEDING_FAMILY_MANIFEST.json',
]
missing = [p for p in required if not p.is_file()]
if missing: fail('V213.4 wildlife contracts missing: ' + ', '.join(str(p.relative_to(ROOT)) for p in missing))
else: ok('V213.4 wildlife family/ecology contracts preserved')

print('IronOath V213.5 STATIC INTEGRATION QA')
for line in checks: print(line)
for line in warnings: print(line)
for line in errors: print(line)
print(f'SUMMARY: PASS={len(checks)} WARN={len(warnings)} FAIL={len(errors)}')
print('UE5.8 UBT compile / Editor PIE: REQUIRED EXTERNALLY')
sys.exit(1 if errors else 0)
