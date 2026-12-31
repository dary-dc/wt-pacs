#!/usr/bin/env python3
"""Every order of events, for each way of keeping the list's promises: twice (a frame written while a copy is on its way),
held (written while the page holds it), unwanted (written though the newest list, arrived, wants it not), never (wanted, and
nothing more will come). Run: python3 -I orders.py [WAY ...]; WIDER=1 for more moves, losses and frames on the way; CUT=1 adds a frame failed on its
way (it never lands, and counts as a loss). LIST-NEVER-TWICE, the cut and 7's let-go set from LIST-NEVER-TWICE-REVIEW."""
import os, sys
from collections import deque

FRAMES = (0, 1, 2)
VIEWS = ((0, 1), (2,), (1, 2))  # the want, in its order: 0→1 jumps away from 0 and 1, 1→0 back
MOVES, LOSSES, REDIALS, ON_THE_WAY = (4, 2, 1, 3) if os.environ.get("WIDER") else (3, 1, 1, 2)
CUT = bool(os.environ.get("CUT"))

# way: (server rule, page rule). Faults put back are marked "fault".
WAYS = {
    "0-none": ("none", "list"),
    "1-written": ("written", "list"),
    "build": ("written", "request"),
    "2-acked": ("open", "list"),
    "3a-leftout": ("leftout", "two-lists"),
    "3b-leftout-acked": ("leftout-acked", "two-lists"),
    "3a+begun": ("leftout", "two-lists+begun"),
    "3a+named-until-landed": ("leftout", "two-lists+named"),
    "6-count": ("count", "count"),
    "7-forget": ("written", "forget"),
    "R-redial": ("written", "redial"),
    "fault:3a-one-list": ("leftout", "list"),
    "fault:3a-clear-on-read": ("leftout-on-read", "two-lists"),
    "fault:7-forget-on-read": ("written-forget-on-read", "forget"),
    "fault:7+leftout": ("leftout", "forget"),
    "fault:6-highest-seen": ("count", "count-highest"),
    "fault:7-forget-unsent": ("written", "forget-unsent"),
    "fault:R-marks-kept": ("written", "redial-keeps-marks"),
    "fault:7-forget-every-had": ("written", "forget-every-had"),
    "fault:7-cut-not-had": ("written", "forget-cut-not-had"),
    "fault:R-cut-not-had": ("written", "redial-cut-not-had"),
}


def run(way):
    server_rule, page_rule = WAYS[way]
    heads = page_rule.endswith("begun") or server_rule == "count"
    acks = server_rule in ("open", "leftout-acked")
    let_go = page_rule.startswith("forget") and page_rule != "forget-every-had"

    # A state: (page, up, server, flight, acks_up, budget). All tuples or frozensets, so it hashes.
    # page = (view, held, landed_here, sent, seen, forget); seen is, under 7, the frames let go since their last forget; server = (slot, pending, marked, written, open, count, numbers, asks)
    def page_list(view, held, landed_here, extra=()):
        order = [f for f in VIEWS[view] if f not in held]
        return tuple(order + [f for f in extra if f not in order and f not in held])

    def begun(flight, held):
        return tuple(sorted({f for f, head, _ in flight if head} - set(held)))

    def message(page, flight, lst, forget=frozenset()):
        view, held, here, sent, seen, _ = page
        n = 0
        while n + 1 in seen:
            n += 1
        if page_rule == "count-highest":
            n = max(seen, default=0)
        return ("list", lst, frozenset(forget), n)

    def send_list(state, force=False, without=None):
        page, up, server, flight, acks_up, budget = state
        view, held, here, sent, seen, forget = page
        extra = begun(flight, held) if page_rule.endswith("begun") else tuple(sorted(seen)) if page_rule.endswith("named") else ()
        lst = page_list(view, held | ({without} if without is not None else frozenset()), here, extra)
        if let_go:
            named = frozenset(f for f in seen if f in lst)
            seen, forget = seen - named, forget | named
        if page_rule == "forget-every-had":
            forget = forget | frozenset(f for f in here if f in lst)
        unchanged = lst == sent if page_rule == "forget-unsent" else (lst, forget) == (sent, frozenset())
        if not force and unchanged:
            return state
        msg = message(page, flight, lst, forget)
        if page_rule == "request":  # the build's sendList: a frame landed here and wanted again is asked by name
            asked = tuple(("request", f) for f in lst if f in here)
            up, here = up + asked, here - set(lst)
        seen = seen | set(lst) if page_rule.endswith("named") else seen
        page = (view, held, here, lst, seen, forget if page_rule.startswith("count") else frozenset())
        return (page, up + (msg,), server, flight, acks_up, budget)

    def apply(server, msg):
        slot, pending, marked, written, open_, count, numbers, asks = server
        if msg[0] == "request":
            return (slot, pending, marked, written, open_, count, numbers, asks + (msg[1],))
        _, lst, forget, n = msg
        if server_rule.endswith("on-read"):
            return (slot, msg, marked, written, open_, count, numbers, asks)
        return adopt((lst, None, marked, written, open_, n, numbers, asks), msg)

    def adopt(server, msg):
        slot, pending, marked, written, open_, count, numbers, asks = server
        _, lst, forget, n = msg
        if server_rule.startswith("leftout"):
            marked = frozenset(f for f in marked if f in lst or (server_rule == "leftout-acked" and f in open_))
        if server_rule.startswith("written"):
            written = written - forget
        if server_rule == "none":
            marked = frozenset()
        return (lst, None, marked, written, open_, max(count, n), numbers, asks)

    def eligible(server, f):
        slot, pending, marked, written, open_, count, numbers, asks = server
        if server_rule in ("none",) or server_rule.startswith("leftout"):
            return f not in marked
        if server_rule.startswith("written"):
            return f not in written
        if server_rule == "open":
            return f not in open_
        if server_rule == "count":
            numbers = dict(numbers)
            return f not in numbers or numbers[f] <= count
        raise ValueError(server_rule)

    def write(state):
        page, up, server, flight, acks_up, budget = state
        if len(flight) >= ON_THE_WAY:
            return None
        if server[1] is not None:
            server = adopt(server, server[1])
        slot, pending, marked, written, open_, count, numbers, asks = server
        if asks:
            f, asks = asks[0], asks[1:]
        else:
            f = next((g for g in slot if eligible(server, g)), None)
            if f is None:
                return None
        n = max(dict(numbers).values(), default=0) + 1 if server_rule == "count" else 0
        fault = "twice" if any(g == f for g, _, _ in flight) else "held" if f in page[1] else None
        if not fault and not up and f not in VIEWS[page[0]]:
            fault = "unwanted"
        numbers = dict(numbers)
        numbers[f] = n
        server = (slot, None, marked | {f}, written | {f}, open_ | {f}, count, frozenset(numbers.items()) if server_rule == "count" else frozenset(), asks)
        flight = tuple(sorted(flight + ((f, False, n),)))
        return (page, up, server, flight, acks_up, budget), f"write {f}", fault

    def land(state, c):
        page, up, server, flight, acks_up, budget = state
        f, _, n = c
        flight = list(flight)
        flight.remove(c)
        view, held, here, sent, seen, forget = page
        page = (view, held | {f}, here | {f}, sent, seen | {n} if server_rule == "count" else seen, forget)
        acks_up = tuple(sorted(acks_up + (f,))) if acks else acks_up
        state = (page, up, server, tuple(flight), acks_up, budget)
        if page_rule.startswith("count") and forget:
            page = (view, held | {f}, here | {f}, sent, page[4], forget - {f})
            return send_list((page, up, server, tuple(flight), acks_up, budget), force=True), f"land {f}, count sent"
        return state, f"land {f}"

    def head(state, c):
        page, up, server, flight, acks_up, budget = state
        flight = list(flight)
        flight.remove(c)
        flight = tuple(sorted(flight + [(c[0], True, c[2])]))
        page = page
        state = (page, up, server, flight, acks_up, budget)
        if page_rule.endswith("begun"):
            state = send_list(state)
        return state, f"head {c[0]}"

    def ack(state, f):
        page, up, server, flight, acks_up, budget = state
        acks_up = list(acks_up)
        acks_up.remove(f)
        slot, pending, marked, written, open_, count, numbers, asks = server
        open_ = open_ - {f}
        if server_rule == "leftout-acked" and f not in slot:
            marked = marked - {f}
        return (page, up, (slot, pending, marked, written, open_, count, numbers, asks), flight, tuple(acks_up), budget), f"ack {f}"

    def redial(state, why):
        page, up, server, flight, acks_up, budget = state
        view, held, here, sent, seen, forget = page
        page = (view, held, frozenset(), None, frozenset(), frozenset())
        state = (page, (), server if page_rule == "redial-keeps-marks" else EMPTY_SERVER, (), (), budget)
        return send_list(state, force=True), why

    def lose(state, f):
        page, up, server, flight, acks_up, (moves, losses, redials) = state
        view, held, here, sent, seen, forget = page
        budget = (moves, losses - 1, redials)
        page = (view, held - {f}, here, sent, seen, forget)
        state = (page, up, server, flight, acks_up, budget)
        why = f"lose {f}"
        if page_rule.startswith("redial") and f in here:
            return redial(state, why + ", redial")[0], why + ", redial"
        if page_rule.startswith("count"):
            page = (view, held - {f}, here, sent, seen, forget | {f})
            return send_list((page, up, server, flight, acks_up, budget), force=True), why
        if page_rule.startswith("two-lists"):
            state = send_list(state, force=True, without=f)
        if page_rule.startswith("forget"):
            gone = seen | {f} if let_go else seen
            return send_list(((view, held - {f}, here, sent, gone, forget), up, server, flight, acks_up, budget)), why
        return send_list(state, force=page_rule in ("list", "request")), why

    def cut(state, c):
        page, up, server, flight, acks_up, (moves, losses, redials) = state
        flight = list(flight)
        flight.remove(c)
        f = c[0]
        state = (page, up, server, tuple(flight), acks_up, (moves, losses - 1, redials))
        view, held, here, sent, seen, forget = page
        if page_rule.endswith("cut-not-had"):
            return state, f"cut {f}"
        if page_rule.startswith("redial"):
            return redial(state, f"cut {f}, redial")
        if let_go:
            return send_list(((view, held, here, sent, seen | {f}, forget),) + state[1:]), f"cut {f}"
        if page_rule == "request":  # docs/WIRE.md: "a client that still wants the frame asks again", as for one landed here
            page = (view, held, here | {f}, sent, seen, forget)
            return send_list((page,) + state[1:], force=f in VIEWS[view]), f"cut {f}"
        return state, f"cut {f}"

    def move(state, view):
        page, up, server, flight, acks_up, (moves, losses, redials) = state
        page = (view,) + page[1:]
        return send_list((page, up, server, flight, acks_up, (moves - 1, losses, redials))), f"move to {VIEWS[view]}"

    def arrive(state):
        page, up, server, flight, acks_up, budget = state
        return (page, up[1:], apply(server, up[0]), flight, acks_up, budget), f"arrive {up[0][0]} {up[0][1]}"

    def steps(state):
        """(next state, what happened, fault or None): the page's moves, then the network's and the server's."""
        page, up, server, flight, acks_up, (moves, losses, redials) = state
        out = []
        if moves:
            out += [(*move(state, v), None) for v in range(len(VIEWS)) if v != page[0]]
        if losses:
            out += [(*lose(state, f), None) for f in sorted(page[1])]
            if CUT:
                out += [(*cut(state, c), None) for c in sorted(set(flight))]
        if redials:
            s, why = redial((page, up, server, flight, acks_up, (moves, losses, redials - 1)), "redial")
            out.append((s, why, None))
        if up:
            out.append((*arrive(state), None))
        w = write(state)
        if w:
            out.append(w)
        for c in set(flight):
            if heads and not c[1]:
                out.append((*head(state, c), None))
            else:
                out.append((*land(state, c), None))
        for f in set(acks_up):
            out.append((*ack(state, f), None))
        return out

    EMPTY_SERVER = ((), None, frozenset(), frozenset(), frozenset(), 0, frozenset(), ())
    start = ((0, frozenset(), frozenset(), None, frozenset(), frozenset()), (), EMPTY_SERVER, (), (), (MOVES, LOSSES, REDIALS))
    start = send_list(start, force=True)
    parent = {start: None}
    queue = deque([start])
    found = {}
    while queue:
        state = queue.popleft()
        nexts = steps(state)
        system = [s for s in nexts if not s[1].startswith(("move", "lose", "redial", "cut"))]
        if not system:
            page = state[0]
            missing = [f for f in VIEWS[page[0]] if f not in page[1]]
            if missing and "never" not in found:
                found["never"] = (trace(parent, state), f"wants {missing}, nothing more will come")
        for nxt, why, fault in nexts:
            if fault and fault not in found:
                found[fault] = (trace(parent, state) + [why], {"twice": f"{why} while a copy is on its way", "held": f"{why} while the page holds it",
                                                        "unwanted": f"{why}, which the page's newest list, arrived, does not want"}[fault])
            if nxt not in parent:
                parent[nxt] = (state, why)
                queue.append(nxt)
    return len(parent), found


def trace(parent, state):
    out = []
    while parent[state]:
        state, why = parent[state]
        out.append(why)
    return out[::-1]


if __name__ == "__main__":
    names = sys.argv[1:] or list(WAYS)
    for way in names:
        states, found = run(way)
        verdict = ", ".join(sorted(found)) or "holds"
        print(f"{way:26} {states:8} states  {verdict}")
        for fault, (steps_, what) in sorted(found.items()):
            print(f"    {fault}: {' / '.join(steps_)}  [{what}]")
