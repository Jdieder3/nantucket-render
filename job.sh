#!/bin/bash
# job.sh n : renders the pieces of the film that plan.txt gives to job n, one per core, and pushes each one as soon as it is done
set -u; N=$1; ROOT=$PWD; B=out/$(sed -n 1p go.txt)/$N
grep -m1 "model name" /proc/cpuinfo; nproc; free -m | head -2
. ./fmt.txt; # BIN, picture size, frame rate, exposures
 echo "using $BIN" # the same program everywhere, so every piece matches the next one to the last bit
command -v ffmpeg >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; }
W=$RUNNER_TEMP/w; mkdir -p $W/seg $W/lock; cat a/p.* | xz -dc -T2 | tar xf - -C $W; [ -d b ] && cp -r b/. $W/; cat c/p.* | xz -dc -T2 | tar xf - -C $W; cat t/p.* | xz -dc -T2 | tar xf - -C $W; [ -d t2 ] && cat t2/p.* | xz -dc -T2 | tar xf - -C $W; for d in x/*/; do [ -d "$d" ] && cat ${d}p.* | xz -dc -T2 | tar xf - -C $W; done; cp $BIN $W/nbfinal; chmod +x $W/nbfinal; cp list.txt $W/
awk -v n=$N '$1==n{print $2,$3,$4,$5,$6}' plan.txt > $W/q.txt; cat $W/q.txt
git config user.name render; git config user.email render@users.noreply.github.com
O=$RUNNER_TEMP/o; git worktree add --orphan -b "$B" $O 2>/dev/null || { git worktree add --detach $O; cd $O; git checkout --orphan "$B"; git rm -rfq .; cd $ROOT; }
one(){ # id first count warm exposures
 cd $W; local t0=$(date +%s) K_=${5:-$SUBK}; ASP=$ASP SUBK=$K_ PRE=$4 RATES=1 ./nbfinal F list.txt $2 $(($2+$3)) $PW 2>/dev/null | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${PW}x${PH} -r $FPS -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -r $FPS -c:v libx264 -preset veryfast -crf $CRF -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 seg/$1.tmp.mp4
 local c=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 seg/$1.tmp.mp4 | tr -d ,); echo "$1 $c of $3 frames in $(( $(date +%s)-t0 )) s"
 [ "$c" = "$3" ] || { echo "BAD $1"; return 1; }
 ( flock 9; cp seg/$1.tmp.mp4 $O/$1.mp4; cd $O; git add $1.mp4; git commit -qm "$1"; for k in 1 2 3 4 5; do git push -q origin "HEAD:refs/heads/$B" && break; sleep $((k*5)); done ) 9>$W/push.lock; }
lane(){ while read -r id f c w k; do mkdir $W/lock/$id 2>/dev/null || continue; one $id $f $c $w $k || { one $id $f $c $w $k || echo "GAVE UP $id"; }; done < $W/q.txt; }
for k in $(seq $(nproc)); do lane & done; wait; ls -la $O
