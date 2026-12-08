#!/usr/bin/env bash
# A net-check run's rows, from its job logs: the job, the region and cloud the log's header names beside the check's own lines,
# scrubbed again of any global address.   lab/net-client/read.sh RUN_ID >> lab/net-client/rows/<date>.txt
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
repo="${GITHUB_REPOSITORY:-dary-dc/wt-pacs}"
run="$1"
gh api "repos/$repo/actions/runs/$run" --jq '"# net-check run \(.id), \(.run_started_at), \(.head_branch) \(.head_sha[:9]), \(.conclusion)"'
for job in $(gh api "repos/$repo/actions/runs/$run/jobs" --jq '.jobs[].id'); do
  echo "job $job"
  # The step's output runs from its group's end to the next group or the job's cleanup.
  gh api "repos/$repo/actions/jobs/$job/logs" | sed -e 's/^\xef\xbb\xbf//' -e 's/^[0-9T:.-]*Z //' | awk '
    /^Region: / { region = $2 } /^Cloud: / { cloud = $2 } /^Version: / && image == "" && seen { image = $2 }
    /^##\[group\]Runner Image$/ { seen = 1 }
    /^##\[group\]Run set -o pipefail/ { printf "region=%s cloud=%s image=%s\n", region, cloud, image; step = 1; next }
    step == 1 && /^##\[endgroup\]/ { step = 2; next }
    step == 2 && (/^##\[group\]/ || /^Post job cleanup/ || /^Cleaning up orphan/) { step = 3 }
    step == 2 { print }'
done | LAB_HOST_URL="" python3 "$here/scrub.py"
