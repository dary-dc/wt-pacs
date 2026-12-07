// node lab/window-size/renderer.test.mjs — the visit's renderer is named only when its CPU growth clearly leads.
import assert from "node:assert/strict";
import { cpuByPid, visitRenderer } from "./renderer.mjs";

const stat = (pid, comm, utime, stime) =>
  `${pid} (${comm}) S 1 1 0 0 -1 4194560 100 0 0 0 ${utime} ${stime} 0 0 20 0 30 0 5000 0 0`;

/** utime and stime are fields 14 and 15, counted after the last ")" so a name holding ") " is no shift; ticks are 1/100 s. */
assert.deepEqual(cpuByPid([stat(4321, "sandboxed_process0:org.chromium.content.app.SandboxedProcessService0:0", 1200, 300), stat(77, "a) b", 50, 7)].join("\n")),
  new Map([[4321, 15], [77, 0.57]]));

/** A pid `cat` could not read (its error went to /dev/null) is absent, not zero. */
assert.deepEqual(cpuByPid(`${stat(5, "x", 1, 1)}\n\n`), new Map([[5, 0.02]]));

/** A clear winner: the fill's decodes in one renderer, an idle tab and a new spare beside it. */
assert.deepEqual(visitRenderer(new Map([[10, 4], [11, 1]]), new Map([[10, 4.1], [11, 19], [12, 0.2]])), { pid: 11, cpuS: 18, runnerUpCpuS: 0.2 });

/** Every renderer reads 0 (Android's hidepid /proc as the browser sees it): no renderer is guessed. */
assert.throws(() => visitRenderer(new Map([[10, 0], [11, 0]]), new Map([[10, 0], [11, 0]])), /no renderer's CPU grew/);

/** A tie, or a winner under twice the runner-up: two renderers worked, which one held the visit is not known. */
assert.throws(() => visitRenderer(new Map(), new Map([[10, 6], [11, 6]])), /not 2× the runner-up/);
assert.throws(() => visitRenderer(new Map(), new Map([[10, 9], [11, 5]])), /not 2× the runner-up/);

/** A lone renderer that grew is the visit's, with no runner-up. */
assert.deepEqual(visitRenderer(new Map(), new Map([[10, 3]])), { pid: 10, cpuS: 3, runnerUpCpuS: null });

console.log("renderer: 7 of 7");
