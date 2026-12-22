state: started
started: 2026-12-22 14:53 UTC
heartbeat: 2026-12-22 14:53 UTC
by: meR4dejB
outputs: (none yet)

## Plan

Decides: does a page's HTTP/3 `fetch` in progress survive a Wi-Fi switch each way on Chromium for Android, against a
server that accepts a moved connection. No: HTTP/3's phone cell closes. Yes: it stays, in its smallest form.
1. Chromium's source at the snapshot's revision: which sessions migrate, on which signal, behind which flags/defaults.
2. The server: the product has no HTTP/3 `GET` path (wtransport refuses a non-CONNECT request), so a lab-only binary on
   the workspace's patched quinn with `migration(true)` as series-server sets it, serving one slow body (60 x 100 KB, 1 a
   second) and logging each connection's peer address every 200 ms. Its page says what it lacks.
3. The page fetches it beside the WebTransport fill in the same round (Chromium told QUIC for that origin and the
   test certificate's key by flags). 20 rounds, Wi-Fi off at 8 s, on at 20 s, `mobile_data_always_on` 0.
4. Page pre-registered and pushed before the first counted run; CI workflow on this branch only; rows committed.
Checked by: per switch, the fetch's bytes after it, its end (complete or error), the server's address change.

## Resume

2026-12-22 14:53 UTC: claimed. Next: the brief.

## Result
