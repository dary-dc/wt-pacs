#!/usr/bin/env bash
# Each mutant: one literal replacement in client/view/controller.js; the controller tests run; the file restored after.
# Run from the root of a checkout of claude/lossless-lost.
f=client/view/controller.js
cp $f $f.orig
run() {
  local name="$1" from="$2" to="$3"
  FROM="$from" TO="$to" python3 -c 'import os,sys;p=sys.argv[1];s=open(p).read();f=os.environ["FROM"];assert f in s, "no match";open(p,"w").write(s.replace(f,os.environ["TO"],1))' $f || { echo "NOMATCH $name"; cp $f.orig $f; return; }
  out=$(timeout 120 node client/view/controller.test.mjs 2>&1 | tail -1)
  case "$out" in *": "*/*" passed") n=${out##*: }; n=${n% passed}; [ "${n%/*}" = "${n#*/}" ] && echo "SURVIVED $name ($out)" || echo "killed   $name ($out)";; *) echo "killed   $name (crash: $out)";; esac
  cp $f.orig $f
}
run "no bound: the hand's ask whatever is in flight" "    if (!this.exactClient || this.#fetching.has(this.#askedAhead)) return;" "    if (!this.exactClient) return;"
run "the unpressed ask never recorded" "    this.#askedAhead = next;" ""
run "the hand only when nothing is in flight (the parent)" "const next = owed(this.current) ? this.current :" "const next = owed(this.current) && !this.#fetching.size ? this.current :"
run "ahead path skipped" ".find(owed);" ".find(() => false);"
run "owed ignores in-flight" " && !this.#fetching.has(i) && " " && "
run "no waiting emit on show" '    if (this.#asked.get(this.current)?.waiting) this.#emit("waiting", { i: this.current });' ""
run "no retry timer" "    setTimeout(() => this.#askExactAhead(), this.#exactRetryMs);" ""
run "waiting never cleared" "    delete slice.waiting;" ""
run "wait on any lost (not only exact slices)" "if (err.lost === true && this.store.exactSlices.has(i))" "if (err.lost === true)"
run "wait emits failed every time" '    if (!slice.waiting) this.#emit("failed"' '    this.#emit("failed"'
run "wait on refused too" "if (err.lost === true && this.store.exactSlices.has(i)) return" "if (this.store.exactSlices.has(i)) return"
run "review: the unpressed ask forgotten when its fetch ends (proposed fix, must pass)" "    this.#fetching.delete(i);
    delete slice.waiting;" "    this.#fetching.delete(i);
    if (this.#askedAhead === i) this.#askedAhead = null;
    delete slice.waiting;"
run "review: a press counts as the unpressed ask" "    this.#asked.set(i, {});
    this.repaint();" "    this.#asked.set(i, {});
    this.#askedAhead = i;
    this.repaint();"
rm $f.orig
