// Chromium's net log (`--log-net-log`), read for the HTTP/3 comparison's element cell: docs/transport/delivery-prior-art.md
// §8.1 (B2, m-b, m-c). A request counts as HTTP/3 only when its own source carries HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION
// to a QUIC session for the arm's host and port; HTTP_STREAM_REQUEST_PROTO is a TCP socket's ALPN and never counts.

/** The log's events with their type and source type named and their time as epoch ms. */
function named(log) {
  const type = Object.fromEntries(Object.entries(log.constants.logEventTypes).map(([k, v]) => [v, k]));
  const source = Object.fromEntries(Object.entries(log.constants.logSourceType).map(([k, v]) => [v, k]));
  const offset = Number(log.constants.timeTickOffset);
  return log.events.map((e) => ({ ...e, type: type[e.type], sourceType: source[e.source.type], at: Number(e.time) + offset }));
}

const header = (headers, name) => headers?.find((h) => h.toLowerCase().startsWith(`${name}:`))?.slice(name.length + 1).trim() ?? null;

/** Each URL request whose URL `match`es: its QUIC session (or null), whether that session is `host`:`port`'s, its `Range` and
 *  `Content-Range`, its status line, and the time of its last body byte. */
export function requests(log, match, { host, port }) {
  const events = named(log);
  const sessions = new Map();
  for (const e of events) {
    if (e.sourceType === "QUIC_SESSION" && e.type === "QUIC_SESSION" && e.phase === 1) sessions.set(e.source.id, e.params);
  }
  const found = new Map();
  for (const e of events) {
    if (e.sourceType !== "URL_REQUEST") continue;
    if (e.type === "REQUEST_ALIVE" && e.phase === 1 && match(e.params?.url ?? "")) found.set(e.source.id, { url: e.params.url, session: null });
    const r = found.get(e.source.id);
    if (!r) continue;
    if (e.type === "HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION") r.session = e.params.source_dependency.id;
    if (e.type === "HTTP_TRANSACTION_QUIC_SEND_REQUEST_HEADERS" || e.type === "HTTP_TRANSACTION_SEND_REQUEST_HEADERS") {
      r.range = header(e.params.headers, "range");
    }
    if (e.type === "HTTP_TRANSACTION_READ_RESPONSE_HEADERS") {
      r.status = e.params.headers?.[0] ?? null;
      r.contentRange = header(e.params.headers, "content-range");
      r.contentLength = Number(header(e.params.headers, "content-length"));
    }
    if (e.type === "URL_REQUEST_JOB_FILTERED_BYTES_READ") r.lastByteAt = e.at;
  }
  return [...found.values()].map((r) => {
    const s = sessions.get(r.session);
    return { ...r, h3: Boolean(s && s.host === host && Number(s.port) === port) };
  });
}

/** The last byte of a `size`-byte file reached by these requests: the latest body byte of a request that ends at the file's
 *  end (a 200 of `size` bytes, or a 206 whose range ends at `size - 1`); null if none does. */
export function fileEnd(found, size) {
  const reaching = found.filter((r) => r.lastByteAt != null && (r.contentRange
    ? Number(r.contentRange.match(/-(\d+)\//)?.[1]) === size - 1
    : / 200\b/.test(r.status ?? "") && r.contentLength === size));
  return reaching.length ? Math.max(...reaching.map((r) => r.lastByteAt)) : null;
}

/** Why the element check is void, or null: no media request, one not on `h3`, or one on a session other than the page's. */
export function elementVoid(media, page) {
  if (!media.length) return "no media request in the net log";
  if (!page?.h3) return "the page itself not on h3";
  const off = media.find((r) => !r.h3);
  if (off) return `a media request not on h3 (${off.status ?? "no response"})`;
  if (media.some((r) => r.session !== page.session)) return "a media request on a new connection";
  return null;
}

/** An HTTP/2 session's flow control as the browser set it (§8.1.1 SC6): each SETTINGS it sent, and its largest receive window. */
export function h2Windows(log) {
  const events = named(log);
  const settings = events.filter((e) => e.type === "HTTP2_SESSION_SEND_SETTINGS").flatMap((e) => e.params?.settings ?? []);
  const windows = events.filter((e) => e.type === "HTTP2_SESSION_UPDATE_RECV_WINDOW").map((e) => Number(e.params?.window_size));
  const initial = settings.map((s) => /SETTINGS_INITIAL_WINDOW_SIZE\) value:(\d+)/.exec(s)?.[1]).find(Boolean);
  return { settings, initialWindow: initial ? Number(initial) : null, recvWindow: windows.length ? Math.max(...windows) : null };
}
