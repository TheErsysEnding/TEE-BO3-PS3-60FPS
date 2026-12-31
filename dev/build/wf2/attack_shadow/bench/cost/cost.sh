#!/bin/sh
# cost.sh version rounds [ENV]: cycles of every list per picture (calculated), summary
N=$1; K=$2; shift 2; S=r20; for x in "$@"; do case "$x" in SNAP=*) S=${x#SNAP=};; esac; done
cd @BO3_WSL@/build/wf2/attack_shadow/bench/cost/run; env ALL=1 KEEP=9999 BLOB=../$N.bin@0xd42000 "$@" timeout 580 /tmp/attack_shadow/cost/$N @BO3_WSL@/logs/snap/$S/mem.bin out/x_ 23,24,25,26,27,28 $K | awk -v n=$N '/^round/ { r=$2+0; l=$4+0; us=$10+0; t[r,l]=us; if (r>=R) R=r; if (l==24 && us>mx) { mx=us; mr=r } } /never|WRONG|bad/ {print}
END { for (l=23;l<=28;l++) { s=0; m=0; c=0; for (r=R-39;r<=R;r++) { s+=t[r,l]; c++; if (t[r,l]>m) m=t[r,l] } printf "%s list %d: first %d us, mean of the last 40 pictures %.1f us, largest of them %d\n", n, l, t[5,l], s/c, m } printf "far list at most %d us (picture %d)\n", mx, mr; s=""; for (r=22;r<=R;r+=6) s=s " " t[r,24]; print "far list every 6 pictures:" s }'
