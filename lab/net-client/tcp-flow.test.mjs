// node lab/net-client/tcp-flow.test.mjs — the fairness flow's goodput is read between the stamps inside its window.
import { goodput } from "./tcp-flow.mjs";

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};
const log = "1000 0\n2000 1000000\n3000 3000000\n4000 6000000\n5000 6500000\n";
// 2 to 4 s: 5 MB in 2 s is 20 Mbit/s; the lead before 2 s and the tail after 4 s are not counted.
check(goodput(log, 1500, 4500) === 20, `window ${goodput(log, 1500, 4500)}`);
check(goodput(log, 1000, 5000) === 13, `whole ${goodput(log, 1000, 5000)}`);
check(goodput(log, 2500, 2900) === null, "one stamp or none is no reading");
check(goodput("", 0, 9) === null, "an empty log is no reading");
console.log(failed ? `${failed} failed` : "tcp-flow: ok");
process.exit(failed ? 1 : 0);
