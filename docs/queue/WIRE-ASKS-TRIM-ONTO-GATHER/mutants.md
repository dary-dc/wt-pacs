# Mutants on claude/release-wire-asks-trim d567d6a38 (2026-12-23)

Each applied alone in this session's container, the named tests run, the file restored. Fixture: the server's own
test fixtures (a 2–200-frame synthetic series), loopback; behaviour only, no time quoted.

| mutant | tests run | result |
| --- | --- | --- |
| goodbye: `forward` turns `Ok(None)` into `Break` without `EndSession` | goodbye-behind-a-fill, FIN-mid-fill, WS-Close-mid-fill | caught (2 fail) |
| goodbye: the planner's `EndSession` arm made `continue` | `end_session_during_a_fill_ends_the_session`, goodbye-behind-a-fill, FIN-mid-fill | caught (2 fail) |
| goodbye: `steps` continues on `Step::End` | goodbye-behind-a-fill, FIN-mid-fill, WS-Close-mid-fill | caught (1 fail) |
| goodbye: the WebSocket writer's `yield_now` removed | `a_websocket_close_mid_fill_is_read_within_a_frame` | caught |
| trim: `?ask=frame:N` honoured again | `an_opening_ask_is_taken_only_whole_and_in_range` | caught |
| trim: `stream_frames`' bounds `#[serde(default)]` again | fod `retired_asks_are_refused_by_name` | caught |
| trim: `end_session` accepted (alias of `end_stream`) | fod `retired_asks_are_refused_by_name` | caught |
