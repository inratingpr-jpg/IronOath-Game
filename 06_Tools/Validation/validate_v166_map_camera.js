const fs=require('fs'),p=require('path');
const root=p.resolve(__dirname,'../..'),js=fs.readFileSync(p.join(root,'08_WebPreview/webgl_game.js'),'utf8'),html=fs.readFileSync(p.join(root,'08_WebPreview/index.html'),'utf8');
const checks={policy:js.includes('MAP_CAMERA_V166'),zoomCursor:js.includes('mapZoomAtScreen'),drag:js.includes('pointerdown')&&js.includes('mapCamera.dragging'),focus:js.includes('mapFocusPlayer'),whole:js.includes('mapShowWholeWorld'),smooth:js.includes('updateMapCamera(dt)'),isolatedHotkeys:js.includes('if(S.mapOpen){')&&js.includes('e.code==="KeyF"'),buttons:html.includes('mapFocusPlayer')&&html.includes('mapWholeWorld')};
let ok=true;for(const [k,v] of Object.entries(checks)){console.log(k,v?'PASS':'FAIL');if(!v)ok=false;}process.exit(ok?0:1);
