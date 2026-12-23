import sys
p="client/transport/downloader.js"; s=open(p).read(); m=sys.argv[1]
R="  session = null;\n  networkMoved = false;\n  dialling = null;\n"
R0="  session = null;\n  dialling = null;\n"
C="      await connect();\n"
A="  session = next;\n"
L="    redials += 1;\n"
assert s.count(R)==1 and s.count(C)==1 and s.count(A)==1 and s.count(L)==1
if m=="after-connect": s=s.replace(C,C+"      networkMoved = false;\n")
elif m=="in-adopt": s=s.replace(R,R0).replace(A,A+"  networkMoved = false;\n")
elif m=="per-attempt": s=s.replace(R,R0).replace(L,L+"    networkMoved = false;\n")
elif m=="never": s=s.replace(R,R0)
else: sys.exit("?")
open(p,"w").write(s)
