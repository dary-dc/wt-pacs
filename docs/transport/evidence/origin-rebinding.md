# Does the default origin rule hold against DNS rebinding?

The question: the default rule ([`../../WIRE.md`](../../WIRE.md) §Which pages may dial) admits a page whose host is
the host the session dialled. Both names are chosen by the page, so can a page on another site rebind a name to the
server and be admitted? Raised 2026-12-07 by a read-only review of `claude/release-v0` (`server/` at `60dc748e1`);
answered 2026-12-08 from the code and the sources below, nothing built, nothing run. *Theory and trace throughout.*

## Sources (read 2026-12-08, quoted verbatim)

WICG *Local Network Access*, Draft Community Group Report, §5.2 *DNS rebinding*: "The mitigation described here
operates upon the IP address which the user agent actually connects to when loading a particular resource. This
check MUST be performed for each new connection made, as DNS rebinding attacks may otherwise trick the user agent
into revealing information it shouldn't. DNS rebinding attacks also mean that local network access checks MUST apply
to all public to local requests".

blink-dev, *Intent to Ship: Local network access restrictions for WebTransport* (19 February 2026), Summary:
"Restricts the ability to make requests to the user's local network using WebTransport, gated behind a permission
prompt."; Estimated milestones: "Shipping on desktop 147 DevTrial on desktop 144 Shipping on Android 147". An intent's
estimate: the release it reached was not checked.

Chrome for Developers, *New permission prompt for Local Network Access* (published 9 June 2025): "This supports
triggering the Local Network Access permission prompt for requests initiated using the JavaScript `fetch()` API,
subresource loading, and subframe navigation." and, "Update (2025-09-29): The Local Network Access permission prompt
is launching in Chrome 142."

## The trace

`server/src/transport/origin.rs` `Origins::SameHost`: the `Origin`'s host is compared with the request's `:authority`
(WebTransport) or `Host` (WebSocket), ignoring case and port. Nothing ties either to a name the server is known by.

1. In the hash-pinned mode (`deploy/server-start.sh` mints a 10-day certificate, SAN `localhost` and `127.0.0.1` only)
   the browser checks the certificate's hash, not its name, so a dial under any name reaches the server.
   `deploy/nginx/wt-pacs.conf.template` answers any `Host` (`server_name _;`) and serves the hash in
   `/wt/dev-transport.json`.
2. A page on `b.attacker.example`, its name rebound to the server's address, dials
   `https://b.attacker.example:4433/` with that hash: `Origin` host and `:authority` host are equal, so it is admitted
   and served the series.

**Where it reaches nothing.** A certificate from a public authority (the internet deployment): the name is checked
and `b.attacker.example` fails. A server any program can reach (a public address): `Origin` was never access
control, and a non-browser client needs no rebinding (WIRE.md §Which pages may dial *What this does not do*).

**Where it matters.** A hash-pinned server reachable only from the visitor's own network: a laptop (`127.0.0.1`) or
a LAN host. There the browser is the attacker's way in. Chromium 147 and later (the intent's estimate) put a permission prompt in front of
step 2 (a public page dialling a local address, judged on the address actually connected to, §5.2 above), and
Chromium 142 and later in front of reading the hash with `fetch()`; the visitor must accept both. *Not run*: neither
prompt was seen on this server; Firefox's and Safari's behaviour was not read.

## Options and their cost

| option | what it costs | what it closes |
| --- | --- | --- |
| **fix**: a server flag naming the host the page dials; `SameHost` also requires the authority's host to equal it; `server-start.sh` passes `WT_URL`'s host | about 10 lines of Rust, a test, one shell line; a page that dials another name for the same server (`localhost` for `127.0.0.1`) is then refused unless listed | the rebound name, on every engine, without a prompt |
| **fix by the certificate**: compare against the certificate's names | nothing in the hash mode, whose certificate names only `localhost` and `127.0.0.1` | nothing where it matters |
| **document** | one line in WIRE.md | nothing; a deployer knows the scope |
| **leave** | none | nothing |

## Verdict, with its scope

**Document in V0; the fix waits for who may open a study.** The exposure needs a hash-pinned server on a private
network, a visitor on that network who accepts Chromium's prompts (from 147, estimated), and real studies on that server.
V0's hosts are the internet deployment (an authority's certificate) and the lab host (reachable by any program,
synthetic and smoke series). Any access control a study gets (the owner's open question) closes this too, so the flag would be
built for a future that may not arrive. *Theory*: no rebinding was run, no prompt observed.
