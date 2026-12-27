import socket,subprocess,sys,time,signal
args=sys.argv[1:]
srv=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); srv.bind(("127.0.0.1",0)); sp=srv.getsockname()[1]
p=subprocess.Popen([sys.executable,"/home/user/wt-pacs/lab/scripts/link_impair.py","--udp",f"127.0.0.1:47555:{sp}" if False else f"47555:{sp}","--rate-kbit","10000","--delay-ms","5"]+args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
time.sleep(1.0)
cl=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); cl.settimeout(0.3)
cl.sendto(b"hi",("127.0.0.1",47555))
d,addr=srv.recvfrom(2000)
for i in range(200): srv.sendto(b"x"*1400,addr)
n=0
try:
    while True: cl.recv(2000); n+=1
except socket.timeout: pass
p.send_signal(signal.SIGTERM); out=p.communicate(timeout=5)[0]
print(args,"received",n,[l for l in out.splitlines() if "server->client" in l][:1])
