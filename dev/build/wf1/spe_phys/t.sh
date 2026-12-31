#!/bin/sh
# t.sh kind image... : plays the capture with the original and with the new image
P=@BO3_WSL@/build/wf1/r2_waitscene
k=$1; shift
for f in "$@"; do
if [ $k = phys ]; then ./simrun img=$f,$P/spe_nuge_collision.bin caps=cap/fire_1_phys.bin n=1 q=0; else ./simrun img=$P/spe_nuge_physics.bin,$f caps=cap/fire_0_coll.bin n=1 q=0; fi
done
