// One process's memory in `adb shell dumpsys meminfo`'s summary, in kB. window-size.md §4
/** Its line in "Total PSS by process:" and, where Android prints it, "Total RSS by process:"; null where absent. */
export function byPid(text, pid) {
  const read = (kind) => {
    const section = new RegExp(`^Total ${kind} by process:\\n((?:[ \\t]+\\S.*(?:\\n|$))*)`, "m").exec(text)?.[1] ?? "";
    const line = section.split("\n").find((l) => new RegExp(`\\(pid ${pid}[ )]`).test(l));
    return line ? Number(/([\d,]+)K:/.exec(line)[1].replaceAll(",", "")) : null;
  };
  return { pssKb: read("PSS"), rssKb: read("RSS") };
}
