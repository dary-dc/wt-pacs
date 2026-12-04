#!/usr/bin/env bash
# Each mutant: one sed on client/view/controller.js; the controller tests run; restored after.
cd /tmp/claude-0/mut
f=client/view/controller.js
run() {
  local name="$1" expr="$2"
  cp $f /tmp/claude-0/probe/ctl.bak
  sed -i "$expr" $f
  if cmp -s $f /tmp/claude-0/probe/ctl.bak; then echo "NOOP  $name"; else
    out=$(timeout 60 node client/view/controller.test.mjs 2>&1 | tail -1)
    echo "$out" | grep -q "passed" && [ "$(echo "$out" | sed 's/.*: \([0-9]*\)\/\([0-9]*\).*/\1 \2/' | awk '{print ($1==$2)}')" = 1 ] && echo "SURVIVED $name ($out)" || echo "killed $name ($out)"
  fi
  cp /tmp/claude-0/probe/ctl.bak $f
}
run "hand's ask bounded to none in flight (old rule back)" 's/    if (owed(this.current)) return void this.#fetchExact(this.current);/    if (owed(this.current) \&\& !this.#fetching.size) return void this.#fetchExact(this.current);/'
run "owed ignores in-flight" 's/ \&\& !this.#fetching.has(i) \&\& / \&\& /'
run "no waiting emit on show" 's/    if (this.#asked.get(this.current)?.waiting) this.#emit("waiting", { i: this.current });//'
run "no retry timer" 's/    setTimeout(() => this.#askExactAhead(), this.#exactRetryMs);//'
run "waiting never cleared" 's/    delete slice.waiting;//'
run "wait on any lost (not only exact slices)" 's/if (err.lost === true \&\& this.store.exactSlices.has(i))/if (err.lost === true)/'
run "wait emits failed every time" 's/    if (!slice.waiting) this.#emit("failed"/    this.#emit("failed"/'
run "wait on refused too" 's/if (err.lost === true \&\& this.store.exactSlices.has(i)) return/if (this.store.exactSlices.has(i)) return/'
