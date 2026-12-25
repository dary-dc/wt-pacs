# one job on the lab host and its answer: hostjob.sh COMMIT40 SCRIPT SLUG [ARGS...]
S=/home/dardev/phone-sitting-2026-12-25; R=~/Desktop/projects/wt-pacs; c=$1 script=$2 slug=$3; shift 3
id=$(date -u +%Y%m%d-%H%M)-$slug; W=$S/jobs; git -C $R fetch -q origin lab-host/jobs lab-host/results
[ -d $W ] || git -C $R worktree add -q --detach $W origin/lab-host/jobs; cd $W && git checkout -q --detach origin/lab-host/jobs
python3 -I -c 'import json,sys; print(json.dumps({"commit":sys.argv[1],"script":sys.argv[2],"args":sys.argv[3:],"timeout_s":900}))' $c $script "$@" > jobs/$id.json; cat jobs/$id.json
git add jobs/$id.json && git -c user.name=dary-dc -c user.email=crespoydelgado@gmail.com commit -q -m "job: PHONE-SITTING-B1, $id" && git push -q origin HEAD:lab-host/jobs || { echo "job not pushed"; exit 1; }
for i in $(seq 45); do git -C $R fetch -q origin lab-host/results; git -C $R show origin/lab-host/results:results/$id/status.json 2>/dev/null && break; sleep 4; done
git -C $R show origin/lab-host/results:results/$id/out.txt 2>/dev/null | tail -8 | cut -c1-200 || echo "no answer yet: $id"
