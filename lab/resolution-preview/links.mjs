/** link_impair.py's Gilbert–Elliott pair for a mean loss in percent, bursts of 3.5 packets: claude/delivery lab/delivery/plan.mjs `ge`. */
export const ge = (mean) => { const r = 100 / 3.5, m = mean / 100; return ["--loss-model", "ge", "--ge-p", (m * r / (1 - m)).toFixed(5), "--ge-r", r.toFixed(4)]; };
