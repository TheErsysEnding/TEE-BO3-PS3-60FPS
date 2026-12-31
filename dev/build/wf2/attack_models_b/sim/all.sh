#!/bin/sh
# all.sh runs [name=value ..] : all six lists, both snapshots, both command pools
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
n=$1; shift
for s in ${SNAPS:-r20c fire}; do for f in ${FDS:-0 1}; do echo "== $s fd $f"; for j in ${JOBS:-depth:29,30 sm:1,8 bsp:0,7}; do ../spe $s.txt ${j%:*} ${j#*:} $f ${j%:*}${SUF}_o.img ${j%:*}${SUF}_n.img ${BLOB:-filt.bin}@${EA:-d98000} $n "$@"; done; done; done
