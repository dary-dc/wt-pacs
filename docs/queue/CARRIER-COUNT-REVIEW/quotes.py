"""Check every double-quoted span in bbr-cost.md §6 against the fetched sources, whitespace and typographic quotes normalised."""
import re, sys, pathlib
page, srcdir = pathlib.Path(sys.argv[1]).read_text(), pathlib.Path(sys.argv[2])
sec = page[page.index("## 6 ·"):page.index("## Fixtures and limits")]
def norm(s):
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("ﬁ", "fi").replace("ﬂ", "fl")
    s = re.sub(r"-\s*\n\s*", "-", s)  # hyphen at a line end: keep the hyphen, join
    return re.sub(r"\s+", " ", s).strip()
srcs = {p.stem: norm(p.read_text(errors="replace")) for p in srcdir.glob("*.txt")}
srcs_nohyph = {k: v.replace("- ", "") for k, v in srcs.items()}
quotes = re.findall(r'"([^"]{12,})"', sec.replace("\n", " "))
for q in quotes:
    parts = [norm(p) for p in re.split(r"\s*\[(?:\.\.\.|…)\]\s*", q) if p.strip()]
    hits = [k for k, v in srcs.items() if all(p in v for p in parts)]
    if not hits:
        hits = [k + "(hyphen-joined)" for k, v in srcs_nohyph.items() if all(p.replace("- ", "") in v for p in parts)]
    print(("OK   " if hits else "MISS ") + ",".join(hits) + " | " + q[:110])
