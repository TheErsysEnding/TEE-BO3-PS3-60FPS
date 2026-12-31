#!/bin/sh
# strictauto.sh runs : the strict interpreter of attack_models_b with my filter and driver, switch with bit 40 (4d first part, 7d both), against the same runs without the bit
D=@BO3_WSL@/build/wf2; N=${1:-6}; B=$D/models/v2/filt/filt.bin
cd $D/attack_models_b/sim/run || exit 1
for sw in 0xd 0x4d; do for s in r20c33 fire33; do for f in 0 1; do for j in "depth 29,30" "sm 1,8" "bsp 0,7"; do set -- $j; echo "== $s $f $j $sw"; ../spe $s.txt $1 $2 $f $1_o.img $1_n.img $B@d98000 $N print=3 sw=$sw 2>&1 | cut -c1-300; done; done; done; done
cd $D/models/v2/strict/run || exit 1
for sw in 0x3d 0x7d; do for s in r20c33 fire33; do for f in 0 1; do echo "== $s $f lit 2,13 $sw"; ../spe $s.txt lit 2,13 $f lit_o.img lit_n.img blob.bin@d98000 $N print=3 sw=$sw 2>&1 | cut -c1-300; done; done; done
