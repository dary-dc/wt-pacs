state: started
started: 2026-12-06 20:10 UTC
heartbeat: 2026-12-06 20:12 UTC
by: Bn2xs4fk
outputs: (pending) findings in PR 506's body and here
## Resume
Done so far (nothing pushed but this file): at 9dc330535 on SwiftShader, check --zoom1 and the full check green; the parent's paint-worker.js with the new cells: 32 FAIL (16 a DPR), as reported; non-edge lines identical but the fractional shares; mutants reproduce swiftshader-mutants.txt line for line; cost rows re-read (0.0175 ms, IQR 0.005-0.035, 78/100; A/A 0.0025, 50/100); three cells computed by hand; CI's gate at 9dc330535 ran native.mjs --zoom1 on lavapipe, every edge cell covered. Next: a scratch probe of a quad snapped to whole pixels with no scissor (is the cost avoidable), then the findings into PR 506's body and here.
