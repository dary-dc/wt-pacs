// The seeded order redrawn (run.mjs orderOf, rewritten here) and set against each round's visits by their time; run from lab/controllers-same-start at b030766a5b.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
const ARMS=["B","BB","C","C12"], CELLS=["open","jump","scroll","flick","pause"];
function orderOf(seed, link, round){const v=ARMS.flatMap(a=>CELLS.map(c=>`${a}/${c}`));let h=createHash("sha256").update(`${seed}/${link}/${round}`).digest();let k=0;
const next=()=>{if(k+4>h.length){h=createHash("sha256").update(h).digest();k=0;}const x=h.readUInt32LE(k);k+=4;return x;};
for(let i=v.length-1;i>0;i--){const j=next()%(i+1);[v[i],v[j]]=[v[j],v[i]];}return v;}
let bad=0,n=0;
for(const link of ["ord","deep","w3d","w4d","wifi","l01","l05","l1"]){
 const rows=readFileSync(`rows/${link}.jsonl`,"utf8").split("\n").filter(Boolean).map(JSON.parse);
 const seen=new Map();
 for(const r of rows){const key=`${r.round}/${r.arm}/${r.cell}`; seen.set(key,(seen.get(key)||0)+1);}
 const dup=[...seen].filter(([k,c])=>c>1); if(dup.length) console.log(link,"dup",dup);
 for(let rd=0;rd<6;rd++){const got=rows.filter(r=>r.round===rd).sort((a,b)=>a.at<b.at?-1:1).map(r=>`${r.arm}/${r.cell}`);
  const want=orderOf("controllers-same-start-2026-12-27",link,rd); n++;
  if(got.join()!==want.join()){bad++;console.log(link,rd,"got",got.length,"mismatch");}}
 // rounds in sequence?
 const rs=rows.map(r=>r.round); const sorted=[...rows].sort((a,b)=>a.at<b.at?-1:1).map(r=>r.round);
 if(sorted.some((x,i)=>i&&x<sorted[i-1])) console.log(link,"rounds not in time order");
 console.log(link, rows.length, "seeds", [...new Set(rows.map(r=>r.seed))].join(), "first", rows.map(r=>r.at).sort()[0], "last", rows.map(r=>r.at).sort().at(-1));
}
console.log("rounds checked",n,"mismatched",bad);
