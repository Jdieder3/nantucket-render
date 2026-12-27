#!/bin/bash
# job.sh n : does line(s) n of plan.txt and pushes whatever lands in out/ to its own branch
set -u; N=$1; ROOT=$PWD; RUN=$(sed -n 1p go.txt); B=bout/$RUN/$N; export OUT=$RUNNER_TEMP/out HBM=$HOME/bl/hbm; mkdir -p $OUT; export BL="$HOME/bl/blender/blender -b -noaudio --factory-startup --python-exit-code 3 -t $(nproc)"
git config user.name render; git config user.email render@users.noreply.github.com
command -v ffmpeg >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; }
push(){ ( flock 9; cd $OUT; [ -d .git ] || { git init -q -b x; git config user.name render; git config user.email render@users.noreply.github.com; git config http.postBuffer 524288000; git remote add origin "$(git -C $ROOT remote get-url origin)"; git config --local "http.https://github.com/.extraheader" "$(git -C $ROOT config --get http.https://github.com/.extraheader)"; }
 git add -A . ; git commit -qm "$RUN $N" || exit 0; for k in 1 2 3 4 5; do git push -qf origin "HEAD:refs/heads/$B" && break; sleep $((k*4)); done ) 9>$RUNNER_TEMP/push.lock; }
export -f push; export ROOT RUN N B
awk -v n=$N 'NF&&$1==n{sub(/^[0-9]+[ \t]+/,"");print}' plan.txt > $RUNNER_TEMP/todo.sh; cat $RUNNER_TEMP/todo.sh; t0=$(date +%s)
[ -n "$(git -C $ROOT ls-remote origin refs/heads/bstop/$RUN 2>/dev/null)" ] && { echo stopped; exit 0; }
( while sleep 80; do push >/dev/null 2>&1; [ -n "$(git -C $ROOT ls-remote origin refs/heads/bstop/$RUN 2>/dev/null)" ] && { touch $RUNNER_TEMP/stop; pkill -f blender/blender; }; done ) & PP=$!
bash $RUNNER_TEMP/todo.sh > $OUT/log$N.txt 2>&1; c=$?; kill $PP 2>/dev/null; wait $PP 2>/dev/null; echo "exit $c after $(( $(date +%s)-t0 )) s" | tee -a $OUT/log$N.txt; tail -40 $OUT/log$N.txt; push; exit $c
