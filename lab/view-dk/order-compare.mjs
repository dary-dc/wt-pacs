// VIEW-DK-DESIGN: the default (wantFrom) and on demand against the window's decode part (windowOrder), the same inputs. docs/client/evidence/ask-model.md §14.2
import { wantFrom, windowOrder } from "../../client/view/controller.js";
const cases = [];
for (const [n, w, g] of [[50, 20, 1], [50, 20, 8], [50, 16, 8], [250, 120, 1], [50, 50, 8], [64, 1, 1], [64, 1, 8]])
  for (const c of [0, 7, 25, n - 1]) for (const toward of [0, 1, -1]) for (const wanted of [new Set(), new Set([Math.floor(c / g) + 1])]) {
    const p = wantFrom(c, n, true, w, g, wanted, toward);
    const { order, decode } = windowOrder(c, n, w, g, wanted, toward);
    const v = order.slice(0, decode);
    const sameSet = p.length === v.length && p.every((i) => v.includes(i));
    const sameOrder = sameSet && p.every((i, k) => v[k] === i);
    const f = wantFrom(c, n, false, w, g);
    cases.push({ n, w, g, c, toward, wanted: [...wanted].join(), p: p.length, v: v.length, sameSet, sameOrder, f: f.join() });
  }
const by = (k) => cases.filter((x) => x[k]).length;
console.log(`cases ${cases.length}; P's decode set = window's decode part: ${by("sameSet")}; same order too: ${by("sameOrder")}`);
for (const x of cases.filter((x) => !x.sameSet).slice(0, 12)) console.log("set differs", JSON.stringify(x));
for (const x of cases.filter((x) => x.sameSet && !x.sameOrder).slice(0, 6)) console.log("order differs", JSON.stringify(x));
const one = (n, g, c) => windowOrder(c, n, 1, g).decode;
console.log("window's decode count at w = 1: g1", one(64, 1, 7), "g8", one(64, 8, 7), "(on demand asks [c]; the downloader widens it to c's group)");
