"""Which client files run in a script engine with no web view: python3 -I scan.py [repo root]."""
import pathlib
import re
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
SKIP = re.compile(r"^client/(contract/|decode/wasm/|native/|scripts/)|check\.mjs$|crafted\.mjs$|stand-in\.mjs$|\.test\.|/test/|/dist/|\.browser\.mjs$")

PAGE = {
    "document": r"\bdocument\b",
    "window": r"\bwindow\.",
    "canvas": r"\b(OffscreenCanvas|getContext|transferControlToOffscreen|HTMLCanvasElement)\b",
    "Worker": r"\bnew Worker\b|\bself\.(postMessage|onmessage|addEventListener)\b|\bimportScripts\b",
    "fetch": r"\bfetch\(",
    "WebTransport": r"\bWebTransport\b",
    "WebSocket": r"\bWebSocket\b",
    "navigator": r"\bnavigator\.",
    "storage": r"\b(localStorage|sessionStorage|indexedDB)\b",
    "location": r"\b(location|history)\.",
    "WebAssembly": r"\bWebAssembly\.",
    "VideoDecoder": r"\b(VideoDecoder|VideoFrame|EncodedVideoChunk)\b",
    "streams": r"\b(ReadableStream|WritableStream)\b",
    "crossOriginIsolated": r"\bcrossOriginIsolated\b",
    "events": r"\baddEventListener\(",
    "crypto": r"\bcrypto\.",
}
HOST = {
    "timers": r"\b(setTimeout|setInterval|clearTimeout|queueMicrotask)\b",
    "performance": r"\bperformance\.",
    "requestAnimationFrame": r"\brequestAnimationFrame\b",
    "MessageChannel": r"\bMessageChannel\b",
    "shared memory": r"\b(SharedArrayBuffer|Atomics)\b",
    "TextDecoder": r"\bText(De|En)coder\b",
    "structuredClone": r"\bstructuredClone\b",
    "import.meta": r"\bimport\.meta\b",
    "dynamic import": r"\bimport\(",
    "console": r"\bconsole\.",
}
IMPORT = re.compile(r"""^\s*(?:import|export)\b[^'"]*?from\s*['"](\.[^'"]+)['"]|\bimport\s*\(?\s*['"](\.[^'"]+)['"]""", re.M)


def code(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(^|[^:\\])//.*", r"\1", text)


def hits(text, table):
    return sorted(name for name, rx in table.items() if re.search(rx, text))


def resolve(src, spec):
    p = (src.parent / spec).resolve()
    for cand in (p, p.with_suffix(".js"), p.with_suffix(".ts"), p.with_suffix(".mjs")):
        if cand.is_file():
            return cand.relative_to(ROOT).as_posix()
    return None


files = {}
for path in sorted((ROOT / "client").rglob("*")):
    rel = path.relative_to(ROOT).as_posix()
    if path.suffix not in (".js", ".ts", ".mjs") or SKIP.search(rel):
        continue
    text = code(path.read_text(encoding="utf8"))
    if re.search(r"""from\s*['"]node:""", text):
        continue
    deps = [resolve(path, a or b) for a, b in IMPORT.findall(text)]
    lines = sum(1 for line in text.splitlines() if line.strip())
    files[rel] = (lines, hits(text, PAGE), hits(text, HOST), [d for d in deps if d])


def touched(rel, seen):
    if rel in seen or rel not in files:
        return set()
    seen.add(rel)
    _, page, _, deps = files[rel]
    out = {rel} if page else set()
    for d in deps:
        out |= touched(d, seen)
    return out


totals = {}
rows = []
for rel, (lines, page, host, deps) in files.items():
    below = sorted(touched(rel, set()) - {rel})
    if page:
        verdict = "touches the page"
    elif below:
        verdict = "unchanged itself; an import touches the page"
    elif host:
        verdict = "unchanged, over host globals"
    else:
        verdict = "unchanged"
    totals[verdict] = totals.get(verdict, 0) + lines
    rows.append((rel, lines, page, host, below, verdict))

print("| file | code lines | touches the page | host globals | imports that touch the page | verdict |")
print("| --- | ---: | --- | --- | --- | --- |")
for rel, lines, page, host, below, verdict in rows:
    print(f"| `{rel}` | {lines} | {', '.join(page) or '—'} | {', '.join(host) or '—'} | "
          f"{', '.join('`' + b.removeprefix('client/') + '`' for b in below) or '—'} | {verdict} |")
print()
for verdict, lines in totals.items():
    print(f"* {verdict}: {lines} code lines")
