#!/bin/sh
# lt.sh runs : r_draw_lit with the driver and the newest common filter: alone, behind another list without reloading, nearly full command memory, made-up picture before, switches
cd @BO3_WSL@/build/wf2/attack_models_b/lit2/run || exit 1; N=${1:-20}; B=${BLOB:-lit.bin}; I=${IMG:-lit_n3456.img}
go() { t="$*"; s=$1; f=$2; k=$3; n=$4; shift 4; timeout 200 ../spe $s.txt lit $k $f lit_o.img $I $B@d98000 $n print=${PR:-3} "$@" 2>&1 | grep -v "write outside of own blocks\|pieces \|original errors\|used .* quadwords\|^lit " | cut -c1-300 | sed "s/^/$t: /"; }
for s in ${SNAPS:-r20c33 fire33}; do
for f in ${FDS:-0 1}; do go $s $f 2,13 $N sw=0x3d vb=1; done
for p in "2 13" "13 2" "2 2" "13 13"; do set -- $p; go $s 0 $1 $N prev=$2 sw=0x3d capchk=0; done
[ -n "$SHORT" ] && continue
for u in 0x34c000 0x35c000 0x368000; do go $s 0 2,13 4 sw=0x3d used=$u; done
for p in "0x174000 0" "0x2a0000 30" "0x340000 0" "0x340000 25" "0x36c000 56" "0xffffffff 3"; do set -- $p; go $s 1 2,13 4 sw=0x3d pprev=$1 pnote=$2; done
for w in 0 0xd 0x10 0x20 0x3f; do go $s 0 2,13 3 sw=$w count=0x2c9e600 capchk=0; done
for b in "50 10" "2000 200"; do set -- $b; go $s 0 2,13 2 sw=0x3d lat=$1 alat=$2 bw=80; done
done
