#!/bin/sh
# go.sh snap job kinds fd runs [name=value ..]
cd @BO3_WSL@/build/wf2/attack_models_b/sim/run || exit 1
s=$1; j=$2; k=$3; f=$4; n=$5; shift 5
exec ../spe $s.txt $j $k $f ${j}${SUF}_o.img ${j}${SUF}_n.img ${BLOB:-filt.bin}@${EA:-d98000} $n "$@"
