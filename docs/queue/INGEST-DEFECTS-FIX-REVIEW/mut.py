import subprocess, sys
M = {
 "I1": ("ingest/receiver/src/study_db.rs", """            change.written = written
                .iter()
                .filter_map(|row| current(&tx, row.level, &row.uid).transpose())
                .collect::<Result<_>>()?;
            return Ok(change);""", """            change.written = written;
            return Ok(change);"""),
 "I4": ("ingest/receiver/src/study_db.rs", """            if header.kind == Kind::Update && row.level == Level::Instance {
                keeps_bundle_layout(&old, row)?;
            }
""", ""),
 "I4-number": ("ingest/receiver/src/study_db.rs", """            && group::instance_number(&old.bytes)? == group::instance_number(&new.bytes)?,""", ","),
 "I2": ("ingest/receiver/src/merge.rs", "for key in merged.keys().chain(added.keys())", "for key in added.keys()"),
 "I3": ("carrier/sender/src/lib.rs", "    if new.peek().is_none() {", "    if !revisions.is_empty() && new.peek().is_none() {"),
}
T = [("pacs-receiver","an_update_to_number_of_frames_is_refused_and_no_merge_drops_a_frame"),
     ("pacs-receiver","an_update_to_instance_number_is_refused"),
     ("pacs-receiver","an_addition_omitting_a_key_is_refused"),
     ("pacs-receiver","a_resend_after_a_study_update_is_stored"),
     ("sender","a_series_without_instances_builds_nothing_until_its_first_instance")]
def run():
    out=[]
    for crate,t in T:
        r=subprocess.run(["cargo","test","-q","-p",crate,t,"--","--exact" if False else "--nocapture"],capture_output=True,text=True)
        ok = "0 failed" in r.stdout and " 1 passed" in r.stdout and "FAILED" not in r.stdout
        out.append(f"{t}: {'pass' if ok else 'FAIL'}")
    return out
for name in sys.argv[1:]:
    muts = list(M) if name=="all" else [name]
    saved={}
    for m in muts:
        f,a,b=M[m]; s=saved.setdefault(f,open(f).read()); cur=open(f).read()
        assert cur.count(a)==1,(m,cur.count(a)); open(f,"w").write(cur.replace(a,b))
    try:
        print(f"== mutant {name}"); print("\n".join(run()))
    finally:
        for f,s in saved.items(): open(f,"w").write(s)
