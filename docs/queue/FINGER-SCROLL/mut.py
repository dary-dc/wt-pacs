import subprocess, sys
p='client/viewer/touch.js'
orig=open(p).read()
M=[
 ("SLICE_PX = 8","SLICE_PX = 12"),
 ("Math.trunc(total / SLICE_PX)","Math.round(total / SLICE_PX)"),
 ("Math.min(slices - 1, Math.max(0, (target ?? current()) + by))","Math.min(slices, Math.max(-1, gesture.target + by))"),
 ("Math.min(slices - 1, Math.max(0, (target ?? current()) + by))","((target ?? current()) + by + slices) % slices"),
 ("carry: past ? 0 : carry","carry"),
 ("(target === slices - 1 && carry > 0) || ",""),
 (" || (target === 0 && carry < 0)",""),
 ("if (target !== current()) show(current() + Math.sign(target - current()));","show(target);"),
 ("else (stepping = true), frame(step);","else while (target !== current()) show(current() + Math.sign(target - current()));"),
 ("if (at.size === 0) gesture = null;","if (at.size === 0 && gesture?.kind !== \"scroll\") gesture = null;"),
 ("(target ?? current()) + by)","current() + by)"),
 ("if (e.type === \"pointercancel\") target = null;",""),
 ("    } else if (at.size === 2) {\n      target = null;","    } else if (at.size === 2) {"),
 ("if (target === current()) target = null;\n",""),
  ("else if (gesture?.kind === \"pinch\" && gesture.ids.includes(e.pointerId)) gesture = { kind: \"spent\" };",""),
 ("&& gesture.ids.includes(e.pointerId)) gesture = { kind","&& true) gesture = { kind"),
 ("} else if (at.size === 2) {","} else if (at.size >= 2) {"),
 ("panX: m1[0] + f * (pose.panX - m0[0])","panX: m1[0] + (pose.panX - m0[0])"),
 ("zoom: pose.zoom * f","zoom: pose.zoom"),
 ("if (e.pointerType !== \"touch\") return;\n    el.set","if (e.pointerType === \"mouse\") return;\n    el.set"),
 ("button.hidden = !(touchPoints > 0);","button.hidden = false;"),
 ("button.onclick = () => ((windowMode = !windowMode), name());","button.onclick = () => (windowMode = !windowMode);"),
 ("      pause();\n",""),
 ("if (at.size === 1 && windowMode) gesture","if (at.size === 1 && windowMode) pause(), gesture"),
 ("return gesture.drag && level.to","return level.to"),
]
dead=0
for a,b in M:
    if a not in orig: print("MISSING", a); continue
    open(p,'w').write(orig.replace(a,b,1))
    r=subprocess.run(["timeout","20","node","client/viewer/touch.test.mjs"],capture_output=True,text=True)
    k = r.returncode!=0
    dead+=k
    print("killed" if k else "SURVIVED", "|", a[:60], "->", b[:50])
open(p,'w').write(orig)
print(dead, "of", len(M))
