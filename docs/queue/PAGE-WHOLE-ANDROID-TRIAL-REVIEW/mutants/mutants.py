import subprocess, sys, json, pathlib, os
S = sys.argv[1]; f = pathlib.Path('lab/loopback-relay/src/lib.rs')
M = {
 'key-unchecked': ('.any(|f| f.strip_prefix("key=") == Some(&shared.key))', '.any(|f| f.strip_prefix("key=") == Some(&shared.key) || true)'),
 'key-any': ('.any(|f| f.strip_prefix("key=") == Some(&shared.key))', '.any(|f| f.starts_with("key="))'),
 'no-deadline': ('const QUIC_DEADLINE: Duration = Duration::from_secs(1);', 'const QUIC_DEADLINE: Duration = Duration::from_secs(30);'),
 'no-memory': ('shared.udp_dropped.lock().unwrap().insert(network);', ''),
 'no-keep-alive': ('transport.keep_alive_interval(Some(KEEP_ALIVE));', ''),
}
env = dict(os.environ, CARGO_TARGET_DIR='/tmp/pwa-target')
for name, (a, b) in M.items():
    subprocess.run(['git', 'checkout', '--', str(f)], check=True)
    src = f.read_text(); assert src.count(a) == 1, name
    f.write_text(src.replace(a, b))
    subprocess.run('cd lab && cargo build -q --release -p loopback-relay', shell=True, env=env, check=True, capture_output=True)
    out = f'{S}/review-mutants/{name}'
    r = subprocess.run(['timeout', '600', 'lab/page-whole/relay_checks.sh', out], env=env, capture_output=True, text=True)
    rows = [json.loads(l) for l in open(f'{out}/relay-checks.jsonl')]
    print(name, 'exit', r.returncode, 'failed:', ' '.join(x['check'] for x in rows if not x['pass']), flush=True)
subprocess.run(['git', 'checkout', '--', str(f)], check=True)
subprocess.run('cd lab && cargo build -q --release -p loopback-relay', shell=True, env=env, check=True)
