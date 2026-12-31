#!/bin/sh
# ch.sh image blob runs options.. -- chains "a.b.c>k ..": the jobs a, b, c, k one behind the other on one SPE without loading the program again; list k is compared with the original program after the same chain
cd @BO3_WSL@/build/wf2/attack_flat/lit/run || exit 1; B=@BO3_WSL@/build/wf2/attack_models_b/lit2/run; I=$1; L=$2; N=$3; shift 3
for s in ${SNAPS:-r20c33 fire33}; do for f in ${FDS:-0}; do for x in $CHAINS; do c=${x%%>*}; k=${x##*>}; echo "== $s fd$f $c > $k"; timeout 250 ../spe $B/$s.txt lit $k $f $B/lit_o.img $I $L@d98000 $N print=${PR:-3} sw=${SW:-0x3d} vb=1 capchk=0 chain=$c "$@" 2>&1 | grep -v "write outside of own\|pieces \|used .* quadwords\|^lit \|^PERS" | cut -c1-260; done; done; done
