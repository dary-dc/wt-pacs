import subprocess,sys
M=[("client/viewer/telemetry.js","SCHEMA = 6","SCHEMA = 5","node client/viewer/telemetry.test.mjs"),
("client/viewer/telemetry.js","    breaks: breaks.list.map((b) => [...b]),\n","","node client/viewer/telemetry.test.mjs"),
("client/viewer/telemetry.js","    memory: memoryOf(page.memory),\n","","node client/viewer/telemetry.test.mjs"),
("deploy/nginx/wt-pacs.conf.template",'"schema\\":[1-6],','"schema\\":[1-5],',"python3 deploy/visit_kept_test.py"),
("deploy/nginx/wt-pacs.conf.template",'"schema\\":[4-6],\\"from','"schema\\":[4-5],\\"from',"python3 deploy/visit_kept_test.py"),
("server/dev-server.py",'"schema":6,','"schema":5,',"python3 server/dev-server.test.py"),
("client/transport/consumer.js",'if (m.kind === "ended") return void this.#onEnded({ cause: m.cause, code: m.code });','if (m.kind === "ended") return;',"node client/view/view-worker.test.mjs"),
("client/view/view-worker.js",'    onEnded: (e) => emit("ended", e),\n','',"node client/view/view-worker.test.mjs"),
]
for f,o,n,t in M:
    s=open(f).read(); assert s.count(o)==1,(f,o)
    open(f,'w').write(s.replace(o,n))
    r=subprocess.run(t,shell=True,capture_output=True)
    open(f,'w').write(s)
    print("killed" if r.returncode else "SURVIVED", f, o.strip()[:50])
