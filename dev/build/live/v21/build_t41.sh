#!/bin/sh
set -e
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1
V=@BO3@/build/live/v20
V21=@BO3@/build/live/v21
W1=@BO3@/build/wf1
W2=@BO3@/build/wf2
export MORE="spefx@$W1/spe_fx/final2/part.json phys@$W1/spe_phys/final/part.json drawcache@$W1/spe_draw/cache/part.json shcopy@$W1/spe_draw/shpatch/part.json rays@$V/part_rays.json np2@$V/part_np2.json v21@$V21/part_v21.json near@$W2/sim/near/part.json lamps@$W2/attack_lamp/part/final/part.json fxl@$W2/fx/lit/pc/part/part_marks_nd.json ilists@$W2/models/v2/part/final3/part.json"
export FIGS="$W2/attack_order4/final/part.json"
export SHADOW="$W2/shadow/mesh/part/final/part.json"
export FXP="$W2/post/nd/final/part.json"
sh $V/all20.sh t41
export IN=@BO3@/build/patch/zm_t41s.elf
cd @BO3_SH@/src
sh make.sh bo3zm120.json zmt41s "Zombies 21 Test B"
