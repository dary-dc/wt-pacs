import feel
for dec in (0.136, 0.162):
  for init in (7, 17):
    feel.DECODE=dec; feel.INIT=init
    for name,rate,steps in [("25/s for 49 slices (the round's scroll back)",25,49),("a flick of 40 at 60/s",60,40)]:
        print(f"\nD={dec*1000:.0f} ms, {init} held at the start, 7 wanted ahead: {name}")
        print("| mode | painted share | hand's slices kept | stop -> hand's slice (s) | longest still (s) |")
        print("| --- | --- | --- | --- | --- |")
        for m in feel.MODES:
            v=list(feel.run(m,rate,steps).values())
            print(f"| {m} | {v[0]:.2f} | {v[1]:.2f} | {v[2]:.2f} | {v[3]:.2f} |")
