#!/bin/sh
# suite.sh gen [n]: all situations with real numbers, then made-up numbers; prints the largest difference per template
G=$1; N=${2:-32}
run() { t="$1"; shift; python mk.py $G x/s_$G.txt "$@" 2>&1 | grep -v "Programme\|cases$" > x/s_$G.log; awk -v t="$t" '/ blend /{m=$7; if(m>M)M=m; p+=$5; s=$0; sub(/^.*more \[/,"",s); sub(/\].*$/,"",s); split(s,q,/, */); a+=q[1]; b+=q[2]; c+=q[3]; d+=q[4]; e+=q[5]} END{printf "%-40s pixels %8d largest %3d | by 1: %d 2: %d 3: %d 4: %d more: %d\n",t,p,M,a,b,c,d,e}' x/s_$G.log; grep -A1 "^[0-9]* (" x/s_$G.log | awk '$1>3' | head -${SHOW:-0} | cut -c1-420; }
run "real, plain" real n=$N show=2 flags=0 seed=101
run "real, engine numbers of 7 kinds" real eng n=8 show=2 seed=102
run "real, colour changes" real n=$N show=2 flags=16 seed=103
run "real, weapon depth" real n=$N show=2 flags=64 seed=104
run "real, alpha 0 often" real n=$N show=2 flags=128 seed=105
run "real, glow scale of the corner to 8" real n=$N show=2 flags=256 seed=106
run "real, behind the camera" real n=$N show=2 flags=512 seed=107
run "real, all together" real n=$N show=2 flags=976 seed=108
run "real, near 2 (vehicle)" real n=$N show=2 near=2 flags=976 seed=109
run "real, near 1" real n=$N show=2 near=1 flags=976 seed=110
run "real, no soft edge" real n=$N show=2 flags=976 seed=116 hard
run "real, no soft edge, 7 kinds" real eng n=8 show=2 flags=976 seed=117 hard
run "real, no soft edge, near 2" real n=$N show=2 near=2 flags=976 seed=118 hard
run "real, no soft edge, not shortened" real n=$N show=2 flags=976 seed=119 hard noshort
run "made up, no soft edge" wild n=16 show=4 flags=976 seed=120 hard
run "real, not shortened" real n=$N show=2 flags=976 seed=111 noshort
run "real, without mark w" real n=$N show=2 flags=976 seed=112 w0
run "made up" wild n=16 show=4 flags=0 seed=113
run "made up, all together" wild n=16 show=4 flags=976 seed=114
run "made up, not shortened" wild n=8 show=4 flags=976 seed=115 noshort
