import subprocess,sys
M=[
("client/transport/ts/frame-session.ts","    if (stop) stop();\n","    if (stop) void 0;\n","ts"),
("client/transport/ts/frame-session.ts","    else this.cancelled.add(frameIndex);\n","","ts"),
("client/transport/ts/frame-session.ts","(this.stopping?.has(index) || this.cancelled.delete(index))","(this.stopping?.has(index))","ts"),
("client/transport/ts/frame-session.ts","    const w = this.takeWaiter(frameIndex);\n    if (!w) return;","    const w = this.waiters.get(frameIndex);\n    if (!w) return;","ts"),
("client/transport/ts/frame-session.ts",'{ name: "FrameCancelledError" }','{ name: "FrameTimeoutError" }',"ts"),
("client/transport/consumer.js",'    this.#worker.postMessage({ kind: "cancel", index });\n',"","client/transport/consumer.test.mjs"),
("client/transport/consumer.js","{ cancelled: true }","{ lost: true }","client/transport/consumer.test.mjs"),
("client/transport/consumer.js","    this.#waiters.delete(index);\n    w.reject(Object.assign(new Error(`frame ${index} cancelled`)","    w.reject(Object.assign(new Error(`frame ${index} cancelled`)","client/transport/consumer.test.mjs"),
("client/transport/downloader.js",'if (e?.name === "FrameCancelledError") records.delete(index);','if (e?.name === "FrameCancelledError");',"client/transport/downloader.test.mjs"),
("client/transport/downloader.js",'    if (e?.name === "FrameCancelledError") records.delete(index);\n    else if','    if',"client/transport/downloader.test.mjs"),
("client/transport/downloader.js","(cfg.stopOnLeave && session?.cancelFrame(m.index))","(session?.cancelFrame(m.index))","client/transport/downloader.test.mjs"),
("client/view/controller.js","    if (this.stopOnLeave && left !== this.current && this.#fetching.has(left)) this.exactClient.cancel(left);\n","","client/view/controller.test.mjs"),
("client/view/controller.js","if (this.stopOnLeave && left !== this.current","if (left !== this.current","client/view/controller.test.mjs"),
("client/view/controller.js","      if (err.cancelled === true) return this.#left(i);\n","","client/view/controller.test.mjs"),
("client/view/controller.js","this.stopOnLeave ? undefined : order","order","client/view/controller.test.mjs"),
("client/view/controller.js","  #left(i) {\n    this.#fetching.delete(i);","  #left(i) {","client/view/controller.test.mjs"),
("client/view/controller.js","  #left(i) {\n    this.#fetching.delete(i);\n    this.#pauseFill();","  #left(i) {\n    this.#fetching.delete(i);","client/view/controller.test.mjs"),
("client/view/controller.js","    this.#pauseFill();\n    if (this.#askedAhead === i) this.#askedAhead = null;\n  }\n\n  #pauseFill","    this.#pauseFill();\n  }\n\n  #pauseFill","client/view/controller.test.mjs"),
("client/view/controller.js","    this.#pauseFill();\n    this.#askExactAhead();\n  }\n\n  #pauseFill","    this.#pauseFill();\n  }\n\n  #pauseFill","client/view/controller.test.mjs"),
("client/view/controller.js","    this.#pauseFill();\n    this.#askExactAhead();\n  }\n\n  #pauseFill","    this.#askExactAhead();\n    this.#pauseFill();\n  }\n\n  #pauseFill","client/view/controller.test.mjs"),
("client/view/controller.js","  #left(i) {\n    this.#fetching.delete(i);\n    this.#pauseFill();\n    this.#askExactAhead();","  #left(i) {\n    this.#pauseFill();\n    this.#askExactAhead();\n    this.#fetching.delete(i);","client/view/controller.test.mjs"),
("client/view/controller.js","if (!this.exactClient || this.#fetching.has(this.#askedAhead)) return;","if (!this.exactClient) return;","client/view/controller.test.mjs"),
]
for n,(f,a,b,t) in enumerate(M,1):
    s=open(f).read()
    if s.count(a)!=1: print(n,"NOMATCH",f); continue
    open(f,'w').write(s.replace(a,b))
    try:
        if t=="ts":
            subprocess.run("cd client/transport/ts && bash build.sh",shell=True,capture_output=True)
            r=subprocess.run("node client/transport/ts/test/run.mjs",shell=True,capture_output=True,text=True,timeout=300)
        else:
            r=subprocess.run(["node",t],capture_output=True,text=True,timeout=300)
        out=(r.stdout+r.stderr).strip().splitlines()
        print(n,f.split('/')[-1],"KILLED" if r.returncode else "SURVIVED", (out[-1] if out else "")[:150])
    finally:
        open(f,'w').write(s)
subprocess.run("cd client/transport/ts && bash build.sh",shell=True,capture_output=True)
