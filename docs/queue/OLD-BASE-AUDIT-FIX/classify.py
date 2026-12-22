import re,subprocess,sys,collections
P=r'shared (uni |media )?stream|`shared`|stream[ -_]mode|`per-frame`|per-frame (mode|flag|stream)|both stream modes|shared-stream'
out=subprocess.run(['grep','-rnEi',P,'docs','README.md','--include=*.md'],capture_output=True,text=True).stdout.splitlines()
KIND=[(r'/evidence/','dated evidence: a measurement or study at its date'),
(r'^docs/reviews/','a dated review'),(r'^docs/av1/queue\.md|^docs/cloud-queue\.md','the old work queue, dated rows'),
(r'^docs/lines/','a line doc, dated entries'),(r'^docs/proposals/','a dated proposal'),
(r'^docs/merge-readiness\.md','a dated audit of an old base, file:line at that base'),
(r'^docs/adr/stream-shape\.md','the decision record itself: superseded 2026-12-02, adopted 2026-12-11 at its head')]
SPEC={
'docs/native/quic-compared.md':'dated 2026-10-12..14; corrected 2026-12-22 at its head: every stream-mode reading is to 2026-12-11',
'docs/rig-limits.md':'measurement fixtures (the server mode each ran in); `--tcp-rate shared` is the relay\'s option, not a stream mode',
'docs/transport/transport-conclusions.md':'measurement results and dated sections (§2 dated by the audit); one conditional "Not built" note',
'docs/native/README.md':'fixtures of dated runs (the mode each ran in)','docs/native/quic.md':'fixtures of a dated run',
'docs/transport/link-conditions.md':'fixtures of dated runs (shared stream, server commit named)',
'docs/WIRE.md':'dated in its line (:11, :105) or under §An ask during a fill\'s dated head ("the shared stream\'s, to 2026-12-11")',
'docs/decode/browser.md':'WebAssembly shared memory, not a stream',
'docs/devices.md':'a lab protocol\'s arms, dated at :75 ("Since 2026-12-02 ... `--stream-mode` is gone")',
'docs/adr/client-window-depth.md':'§Validated 2026-08-26 and its dated defects: measured on the shared stream',
'docs/adr/frame-framing-and-loop-shape.md':'§1 retraction recorded 2026-08-26: history',
'docs/adr/telemetry-server-pipeline.md':'dated sections; :152 dated; :234 a lab harvest\'s own flag (lab tools out of scope)',
'docs/adr/resolution-fitting-for-large-frames.md':'conditional on each shape, both named','docs/adr/asking-policy.md':'quotes row 211\'s pre-registered result',
'docs/transport/delivery-prior-art.md':'compares prior art to the measured shapes, past tense','docs/ARCHITECTURE.md':'the client\'s contract clause `bothStreamModes` still reads both shapes at the release (client/contract/clauses.ts:280); :1298 `shared` is a buffer variant, not a stream mode',
'docs/glossary.md':'dated: "named the choice while there was one, to 2026-12-02"','docs/design/wire.md':'dated: "to 12-02"','docs/levers.md':'a closed lever, pointing at stream-shape §What would reopen it',
'docs/transport/design.md':'corrected by the audit (Decided row)','docs/client/evidence':'',
}
rows=[]
for l in out:
    f,n,t=l.split(':',2); n=int(n)
    if re.search(r'both streams',t) and not re.search(P.replace('|both stream modes',''),t,re.I): continue
    src=open(f).read().splitlines(); ctx=' '.join(src[max(0,n-4):n+3])
    if re.search(r'orrected 2026-12-2[12]',ctx): c='corrected 2026-12-22 (in place, dated)'
    else:
        c=next((d for r,d in KIND if re.search(r,f)),None) or SPEC.get(f) or 'UNCLASSIFIED'
    rows.append((f,n,c,t.strip()[:110]))
byc=collections.Counter(r[2]=='corrected 2026-12-22 (in place, dated)' for r in rows)
print(f"{len(rows)} hits; corrected in place: {byc[True]}; history: {byc[False]}")
for f,n,c,t in rows:
    print(f"| `{f}:{n}` | {c} | {t.replace('|','/')} |")
