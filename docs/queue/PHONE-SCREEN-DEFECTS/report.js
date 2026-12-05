const ov=(a,b)=>a&&b&&a[0]<b[2]&&b[0]<a[2]&&a[1]<b[3]&&b[1]<a[3];
for (const r of JSON.parse(require("fs").readFileSync(process.argv[2]))) {
  const bad=[...(r.name.includes("tap")?[["counts","bar"]]:[]),["counts","view"],["counts","report"],["strip","counts"],["metrics","slice"],["metrics","quality"],["metrics","number"],["metrics","mark"],["bar","slice"]].filter(([a,b])=>ov(r[a],r[b])).map(x=>x.join("∩"));
  console.log(r.name.padEnd(34), "counts", JSON.stringify(r.counts), "bar", JSON.stringify(r.bar), "view", JSON.stringify(r.view), "|", bad.join(" ") || "none", "|", r.countsText);
}
