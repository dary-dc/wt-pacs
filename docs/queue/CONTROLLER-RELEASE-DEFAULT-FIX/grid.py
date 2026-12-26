import itertools, os, random, subprocess, sys, re
binp, out = sys.argv[1], sys.argv[2]
arms = ["restart", "cubic", "bbr"]
forms = {"unpaced-208k": {}, "unpaced-4m-all": {"RANK_BUF": "4194304", "RANK_CLIENT_BUF": "4194304"}, "paced-20us": {"RANK_RATE_US": "20"}, "paced-20us-q100": {"RANK_RATE_US": "20", "RANK_QUEUE": "100"}}
cells = [(f, a) for f in forms for a in arms]
rng = random.Random(20261226)
with open(out, "w") as o:
    o.write("round\tform\tarm\tbegun\tpassed\tdrops_relay_back\tdrops_client\tlost\trebuilds\tserver_cwnd_end\n")
    for r in range(3):
        order = cells[:]; rng.shuffle(order)
        for f, a in order:
            env = dict(os.environ, RANK_CC=a, **forms[f])
            p = subprocess.run([binp, "a_stream_ranked_after_its_header_is_queued", "--nocapture"], env=env, capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(binp)))
            t = p.stdout + p.stderr
            g = lambda pat: (re.search(pat, t) or [None, "?"])[1]
            o.write("\t".join(map(str, [r, f, a, g(r"begun=(\d+)"), p.returncode == 0, g(r"drops relay_back port=\d+ drops=(\d+)"), g(r"drops client port=\d+ drops=(\d+)"), g(r"ROW server sent=\d+ lost=(\d+)"), g(r"rebuilds=(\d+)"), g(r"ROW server .*cwnd=(\d+)")])) + "\n"); o.flush()
