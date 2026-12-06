state: done
started: 2026-12-06 20:26 UTC
heartbeat: 2026-12-06 20:36 UTC
by: awvVGQoZ
outputs: claude/preview-vs-preview 933000929 (preview-vs-preview.md §13.3, §13.5, §13.6; docs/lines/client.md), f2991f188 (lab/wt-stats/probe.py, rows in docs/client/evidence/preview-run/wt-stats/); no PR (the branch's own)
## Resume

Done. Nothing left for this row; WT-STATS-ENGINES-REVIEW is next.

## Result

1. Chromium (*source*): `getStats()` is behind `WebTransportStats`, "experimental" at stable tag 159.0.8154.59, "stable" at
   160.0.8195.6 and main. Today's stable is 159 (Android 159.0.8154.58, from 12-02); 160 is stable 2027-01-05. 160 fills
   minRtt, smoothedRtt, rttVariation, estimatedSendRate, datagrams; no byte or packet count.
2. Firefox main (*source*) fills the whole draft dictionary but bytesSentOverhead; WebKit main declares two members,
   bytesSent and bytesReceived (application bytes); a shipping Safari not read.
3. The W3C ED of 4 Dec 2026 quoted verbatim: its only rate is estimatedSendRate, the user agent's *send* rate.
4. *Measured* (one load an engine, loopback, the 3-frame smoke fixture, headless): absent on Chrome for Testing 158 and 159,
   present on 159 with the flag and on 160.0.8195.7 (RTTs at ready, a 306 Mbit/s send estimate before any ask);
   Firefox 161.0.1 every member but bytesSentOverhead. WebKit not in the container with WebTransport.
5. Migration (*source*, a code path's absence, no device): Chromium's dedicated WebTransport client at 159, 160, main names
   none; Firefox's neqo glue and Http3Session call none; WebKit's Network.framework group sets none, the framework unread.
6. PREVIEW-BY-LINK's verdict does not move: no engine reads the receive rate at the start; Chromium 160's minRtt at ready
   is a delay, like the metadata fetch's time. §13.6 also records getStats at ready where present (description only).
7. Note for the client: `link()` in session.ts reads packetsSent/packetsLost, absent on Chromium 160 (nothing built).

Fixtures and limits: the dev series-server on loopback, `us_cine_smoke` (3 frames of 19 B), one load an engine, no relay,
no phone, no Safari; sources at the commits and sha256 prefixes named in §13.3.

**For the owner, in plain words.** The question was whether a phone's browser can tell, before it asks for a picture,
how fast the download will be, so it could pick the resolution preview or the AV1 view first. WebTransport has a stats
call meant for this kind of thing, and I checked each browser. Chrome on today's phones (159) hides it; Chrome 160,
due on 5 January, turns it on, but it reports only round-trip times and how fast the *browser* could send, not how fast
it receives. Firefox reports byte counters, from which a receive rate can be computed only after data is already
flowing, which is the same as timing the first frames. Safari's engine keeps two byte counters. So nothing new lets a
page know the download speed at the start, and the earlier conclusion holds: the AV1 view stays the first picture on
phones. Separately, none of the three browsers moves a WebTransport session to a new network on its own; the client's
own reconnect remains what keeps a visit alive across a Wi-Fi to mobile change.
