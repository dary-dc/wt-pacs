import sys; sys.path.insert(0, sys.argv[1])
import cell_test as t
A = t.Sitting(drop={("dbts_a1-r1-app-steps", "row")})
B = t.Sitting(web_mb={"app": 850, "safari": 500})
C = t.Sitting(steps={"app": t.steps_row(decode=650.0)})
Asim = t.Sitting(device="simulator", drop={("dbts_a1-r1-app-steps", "row")})
Csim = t.Sitting(device="simulator", steps={"app": t.steps_row(decode=650.0)})
for n, s in (("A kill", A), ("B 1.7x", B), ("C 650 ms", C), ("A on a simulator", Asim), ("C on a simulator", Csim)):
    print(n, "->", s.verdict())
