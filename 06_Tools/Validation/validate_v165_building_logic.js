const fs=require('fs');const vm=require('vm');
const p=process.argv[2];const s=fs.readFileSync(p,'utf8');
const checks=[
 ['camera-relative aim',s.includes("characterCameraRuntime.orbitYaw:S.yaw")],
 ['7x7 probes',s.includes('probeSteps:7')],
 ['18cm support limit',s.includes('standaloneMaxSupportDrop:.18')&&s.includes('connectedMaxSupportDrop:.18')],
 ['support coverage',s.includes('minSupportCoverage:.30')&&s.includes('supportCoverage')],
 ['reduced snap',s.includes('snapDistance:1.10')],
 ['free 25cm grid',s.includes('freePlacementGrid:.25')],
 ['shared wall block',s.includes('На этой общей грани уже стоит стена')],
 ['structural cascade 2 walls',s.includes('return aliveWalls>=2')]
];
let ok=true;for(const [n,v] of checks){console.log((v?'PASS ':'FAIL ')+n);ok=ok&&v;}process.exit(ok?0:1);
