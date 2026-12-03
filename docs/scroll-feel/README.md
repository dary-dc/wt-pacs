# Scroll feel: four ways to paint a scroll that outruns the frames

A throwaway build on `claude/scroll-feel`, from `claude/eval-release` `c5b811b9b`, to try by hand. Never merged. The
question it serves is Amendment 11's: what the reader should feel when the hand moves faster than pictures can be
ready. It answers nothing by itself; you do, by trying each and writing down what it felt like.

```
 hand (wheel, keys, slider) ─────────────────────────►  slice 30
 frames ready                 0 1 2 3 4 · · · ·        (the decoder is behind)

 newest   paints only the slice under the hand, once it is ready; the slices between are never shown
 every    paints 1, 2, 3, … 30 in turn, as each is ready: the picture trails the hand
 close    every slice while the picture is within ?lag= ms (150) of the hand; past that, slices skipped
          evenly so it keeps within it; the hand still for 100 ms: the slice under it at once
 nearest  at each moment the ready slice nearest the hand, replaced as nearer ones arrive
```

The status line now names **the slice painted** (`frame 12 of 50`) and, beside it, **where the hand is** (`hand at
30`). The slider follows the hand. Everything else is the release as it is.

## Run it on the laptop

From a clean checkout, the demo's prerequisites done once (`README.md` §Demo, *Once, from a fresh checkout*):

```bash
pkill -f 'release/series-server' ; pkill -f 'server/dev-server.py' ; adb reverse --remove-all 2>/dev/null
git fetch origin && git checkout claude/scroll-feel && git pull --rebase
bash client/transport/ts/build.sh
cargo build --release -p series-server
[ -f demo-series/dbts_b1-q8-g1.sbnd ] || scripts/demo-series.sh demo-series dbts_b1    # one set; its time not measured
scripts/demo-pair.sh demo-series dbts_b1-q8-g1      # leave it running; Ctrl-C ends it
```

Open in Chrome, one at a time, reloading between them so each starts cold:

| | the laptop's own pace | the phone's pace on the laptop (each decode floored at 135 ms) |
| --- | --- | --- |
| newest | `http://127.0.0.1:8765/?scroll=newest` | `http://127.0.0.1:8765/?scroll=newest&opts=%7B%22decodeAtLeastMs%22%3A135%7D` |
| every | `http://127.0.0.1:8765/?scroll=every` | `http://127.0.0.1:8765/?scroll=every&opts=%7B%22decodeAtLeastMs%22%3A135%7D` |
| close | `http://127.0.0.1:8765/?scroll=close` | `http://127.0.0.1:8765/?scroll=close&opts=%7B%22decodeAtLeastMs%22%3A135%7D` |
| nearest | `http://127.0.0.1:8765/?scroll=nearest` | `http://127.0.0.1:8765/?scroll=nearest&opts=%7B%22decodeAtLeastMs%22%3A135%7D` |

`close` takes `&lag=300` (or any ms) to try a looser leash. `&fill=0` asks only what the hand reaches, which makes
every mode's difference larger; without it the series also fills in the background, as the release does.

## Run it on the phone

Steps 1, 2 and 4 of `README.md` §The viewer on an Android phone (the cable or Wi-Fi, the firewall, `adb reverse tcp:8765
tcp:8765`), then in place of its step 3:

```bash
. target/phone.env
DIAL=$LAPTOP_IP scripts/demo-pair.sh demo-series dbts_b1-q8-g1
```

On the phone, Chrome: `http://127.0.0.1:8765/?scroll=newest`, then `every`, `close`, `nearest`. No `opts`: the phone
is its own pace.

## What to do with the hand

In each mode, once the first picture is up (the slider appears on the right):

1. **A reading pace**: step slice by slice with the arrow key (laptop) or nudge the slider (phone), about as fast as you
   would read.
2. **A burst**: hold the down arrow, or flick the wheel, or drag the slider quickly from top to bottom; stop dead.
3. **Far past it**: drag the slider end to end and back, twice, as fast as you can; stop dead.

Each time, watch: does the picture move with the hand; when you stop, how long until the slice under your hand shows; is
anything confusing about what is on screen (the label tells which slice it is and where the hand is).

## What it felt like

| mode | device | reading pace | burst | far past it | after stopping | anything wrong |
| --- | --- | --- | --- | --- | --- | --- |
| newest | laptop | | | | | |
| every | laptop | | | | | |
| close | laptop | | | | | |
| nearest | laptop | | | | | |
| newest | laptop, phone pace | | | | | |
| every | laptop, phone pace | | | | | |
| close | laptop, phone pace | | | | | |
| nearest | laptop, phone pace | | | | | |
| newest | phone | | | | | |
| every | phone | | | | | |
| close | phone | | | | | |
| nearest | phone | | | | | |

## What was checked here, and its limits

`lab/scroll-feel/check.mjs` (`NODE_PATH=$(npm root -g) node lab/scroll-feel/check.mjs [--fill 0|1]`) opens each mode in
headless Chromium, moves the hand 30 slices by keys, wheel and slider, and reads the page's own log of hand moves and
paints (`await __scrollLog()` in the console gives it to you too): `newest` paints only the hand's slice; `every` paints
each of the 30 in turn; `close` skips slices once behind and, the hand still, paints only the slice under it; `nearest`
paints slices other than the hand's while the hand is ahead; the label names the painted slice mid-scroll. Green at
`--fill 0` and `--fill 1`; six deliberate breaks each fail it ([`mutants.md`](mutants.md)); rows in [`rows/`](rows/).

**Fixtures and limits.** The check's series is crafted: one 16-bit grey 160 × 160 HTJ2K frame repeated 60 times, so
the paint is cheap and every slice looks the same: it shows which slices are painted, never how a scroll looks. The
phone's pace is a floor of 135 ms on each decode on a cloud host with software WebGL, not a phone. Playwright's wheel
moves the hand slower than its keys (its own rate is in each row as `handPerS`). Not timed, not reviewed for merging:
the numbers in `rows/` are the check's, not a measurement of feel. `dbts_b1` (50 slices, 10-bit) is the only series
the instructions name; ultrasound clips are not tried here. Wrap-around (the left arrow on slice 1 goes to the last
slice) walks the whole series under `every` and `close`: a known oddity of the throwaway.
