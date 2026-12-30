#!/bin/bash
# pool.sh n : a render machine that stays for a while. looks every few seconds for new work on branch q/ID, draws its pieces, pushes them, leaves when nobody has needed it for a while
set -u; ROOT=$PWD; ID=$(sed -n 1p pool.txt); OFF=$(sed -n 5p pool.txt); N=$(( $1 + ${OFF:-0} )); IDLE=$(sed -n 3p pool.txt); LIFE=$(sed -n 4p pool.txt); T0=$(date +%s)
command -v ffmpeg >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; }
# the disk of a runner fills up after a few hours of work and the runner dies without a word (27 of 38 died that way on Dec 28). make room first: none of this is needed to draw
( sudo rm -rf /usr/local/lib/android /opt/ghc /usr/local/.ghcup /opt/hostedtoolcache/CodeQL /usr/share/swift /usr/share/dotnet >/dev/null 2>&1 & )
W=$RUNNER_TEMP/w; mkdir -p $W/{tasks,jobs,lock,seg,xid,bin}; cat a/p.* | xz -dc -T2 | tar xf - -C $W; [ -d b ] && cp -r b/. $W/; for d in c t t2; do [ -d $d ] && cat $d/p.* | xz -dc -T2 | tar xf - -C $W; done; for d in x/*/; do [ -d "$d" ] && { cat ${d}p.* | xz -dc -T2 | tar xf - -C $W; cp ${d}id $W/xid/$(basename $d); }; done
git config user.name render; git config user.email render@users.noreply.github.com
B0=$( (grep -m1 "model name" /proc/cpuinfo; nproc) | git hash-object -w --stdin); C0=$(git commit-tree $(printf '100644 blob %s\tcpu\n' $B0 | git mktree) -m "pool $ID $N"); git push -q -f origin $C0:refs/heads/pool/$ID/$N; echo "ready after $(( $(date +%s)-T0 )) s"
send(){ # run piece
 ( flock 9; local b=$(git hash-object -w $W/seg/$1.$2.mp4); printf '100644 blob %s\t%s.mp4\n' $b $2 >> $W/tree.$1; local c=$(git commit-tree $(git mktree < $W/tree.$1) -m "$2"); for k in 1 2 3 4; do git push -q -f origin $c:refs/heads/out/$1/$N && break; sleep $((k*2)); done; rm -f $W/seg/$1.$2.mp4 ) 9>$W/push.lock; }
one(){ # job file: run id first count warm exposures
 read -r r id f c w k < $W/jobs/$1; ( . $W/tasks/$r/fmt.txt; cd $W; local t0=$(date +%s); ASP=$ASP SUBK=$k PRE=$w RATES=1 ./tasks/$r/nb F tasks/$r/list.txt $f $((f+c)) $PW 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${PW}x${PH} -r $FPS -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -r $FPS -c:v libx264 -preset veryfast -crf $CRF -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 seg/$r.$id.mp4; echo "$r $id $c frames $(( $(date +%s)-t0 )) s" ); send $r $id; }
lane(){ while [ ! -e $W/stop ]; do local got=0; for j in $(ls $W/jobs 2>/dev/null); do mkdir $W/lock/$j 2>/dev/null || continue; got=1; one $j; rm -f $W/jobs/$j; break; done; [ $got = 1 ] || sleep .5; done; }
for k in $(seq $(nproc)); do lane & done
last=; idle=$(date +%s); seq=100000
while true; do now=$(date +%s); [ $((now-T0)) -gt $LIFE ] && [ -z "$(ls $W/jobs)" ] && break
 s=$(git ls-remote origin refs/heads/q/$ID 2>/dev/null | cut -f1)
 if [ -n "$s" ] && [ "$s" != "$last" ]; then if git fetch -q --depth 1 origin $s; then last=$s; F=$(git rev-parse FETCH_HEAD)
   for x in $(git ls-tree --name-only $F x/ 2>/dev/null); do b=$(basename $x); git show $F:$x/id > $W/xid.new; cmp -s $W/xid.new $W/xid/$b || { rm -rf $W/xt; mkdir $W/xt; git archive $F $x | tar xf - -C $W/xt; cat $W/xt/$x/p.* | xz -dc -T2 | tar xf - -C $W; cp $W/xid.new $W/xid/$b; rm -rf $W/xt; }; done
   for r in $(git show $F:kill 2>/dev/null); do for j in $(ls $W/jobs 2>/dev/null); do [ -d $W/lock/$j ] || { [ "$(cut -d' ' -f1 $W/jobs/$j)" = "$r" ] && rm -f $W/jobs/$j; }; done; mkdir -p $W/tasks/$r; done
   for r in $(git ls-tree --name-only $F t/ 2>/dev/null); do r=${r#t/}; [ -d $W/tasks/$r ] && continue; mkdir -p $W/tn; git archive $F t/$r | tar xf - -C $W/tn; chmod +x $W/tn/t/$r/nb; mv $W/tn/t/$r $W/tasks/$r; : > $W/tree.$r; h=$(sha1sum $W/tasks/$r/nb | cut -c1-20); if [ -e $W/bin/$h ]; then ln -f $W/bin/$h $W/tasks/$r/nb; else ln $W/tasks/$r/nb $W/bin/$h; fi
     pri=$(grep -c "^PRI=1" $W/tasks/$r/fmt.txt); while read -r n id f c w k; do [ "$n" = "$N" ] || continue; seq=$((seq+1)); echo "$r $id $f $c $w $k" > $W/j.tmp; mv $W/j.tmp $W/jobs/$([ $pri = 1 ] && echo 0)${seq}_$id; done < $W/tasks/$r/plan.txt; echo "work: $r"; done; fi; idle=$now; fi
 [ -n "$(ls $W/jobs)" ] && idle=$now; [ $((now-idle)) -gt $IDLE ] && break; [ $((now%600)) -lt 4 ] && echo "disk: $(df -BM --output=avail $W | tail -1 | tr -d ' ') free"; sleep 4; done
touch $W/stop; wait; git push -q origin :refs/heads/pool/$ID/$N; echo "left after $(( $(date +%s)-T0 )) s"
