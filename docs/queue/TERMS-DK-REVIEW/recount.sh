#!/usr/bin/env bash
# TERMS-DK-REVIEW's own counts on a tree: run from a checkout of claude/release-v0 at 54d92c0b6.
set -u
P=(client server common carrier ingest scripts ':!**/*.md' ':!client/decode/wasm/built')
c() { printf '%5s occurrences in %3s files : %s\n' "$(git grep -I -o -E "$1" -- "${P[@]}" | wc -l)" "$(git grep -I -l -E "$1" -- "${P[@]}" | wc -l)" "$1"; }
echo "== the page's regexes, product code"
c '\b[Ff]ill(s|ed|ing|Frames|To|_frames|_range|_resumes|_priority|Reader|Handlers|_step)?\b|issueFill|addToFill|armFill|arm_fill|OpeningFill|resuming_fill|queue\.fill'
c '\b(fillMs|fillSize|fill_ms)\b'
c 'keepAhead|keptAhead|keep-ahead'
c 'memoryWindow|memory window'
c '"on-demand"|on demand|onDemand|ON_DEMAND|on_demand'
c '"window"|window: ?\{|\?window=|"window", ?"v0"|"read-ahead"'
c '[Ww]indow(Width|Center|_grey16|_rgb8|Table|_table|Mode|Pass|Step)'
c 'send_window|initial_window|stream_window|connection_window|send-window|initial-window'
c '[Dd]ownloader'
c 'downloadMs|mean download'
echo "== every identifier holding fill, product code (top 25)"
git grep -I -o -h -E '\w*[Ff]ill\w*' -- "${P[@]}" | sort | uniq -c | sort -rn | head -25
c '\.fill\('
c '[Ff]ill'
echo "== bare window, product code"
c '\bwindow\b'
c '\bwindow\.'
echo "== readers of the status line's 'fill N ms' (client, lab, scripts)"
git grep -I -l -E 'fill \\d' -- client lab scripts ':!**/*.md'
echo "== saved or reported fields naming a preset or a mode"
git grep -n -I -E 'preset: page\.preset|report_mode' -- client lab ':!**/*.jsonl' ':!**/*.md'
echo "== the glossary's entries that define keep part and decode part"
grep -n -E '^\| keep-ahead|\*\*keep part\*\*|\*\*decode part\*\*' docs/glossary.md | cut -c1-120
