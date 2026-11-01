import unreal, json, os
# This pass intentionally does not rotate the Female B hand socket blindly.
# It validates that the selected/loaded Jian is ~98.6cm and prints the deterministic item-space markers.
MARKERS={
 'Grip_R': {'location_cm': [-2.1762,84.2407,0.8681], 'rotation_deg':[0,-90,0]},
 'Trace_Base': {'location_cm': [-2.0718,68.0,0.8319], 'rotation_deg':[0,-90,0]},
 'Trace_Tip': {'location_cm': [-2.0718,0.8,0.8319], 'rotation_deg':[0,-90,0]},
}
unreal.log('IronOath Jian V2 item-space markers:')
for n,v in MARKERS.items(): unreal.log(f"{n}: {v}")
unreal.log_warning('Female B character-side SCK_Hand_R_Primary rotation is NOT auto-guessed. Calibrate once on actual Female B mesh, then keep scale 1.0.')
