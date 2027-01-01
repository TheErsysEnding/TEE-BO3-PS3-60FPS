#!/bin/sh
set -e
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1 BUILD=bo3zmt26s
V=@BO3@/build/live/v20
V21=@BO3@/build/live/v21
V22=@BO3@/build/live/v22
W1=@BO3@/build/wf1
W2=@BO3@/build/wf2

# Regenerate ilists final3 with tuned late.S
python $W2/models/v2/late/t_late.py
date > $W2/models/v2/run/auto_ok
python $W2/models/v2/lit/mkpart3.py

cd @BO3_SH@/src
python $V/mkparts.py

MORE="spefx@$W1/spe_fx/final2/part.json phys@$W1/spe_phys/final/part.json collnew@$V22/part_coll.json fxspu@$V22/part_fxspu.json drawcache@$W1/spe_draw/cache/part.json shcopy@$W1/spe_draw/shpatch/part.json rays@$V/part_rays.json np2@$V/part_np2.json v21@$V21/part_v21.json near@$W2/sim/near/part.json lamps@$W2/attack_lamp/part/final/part.json fxl@$W2/fx/lit/pc/part/part_marks_nd.json ilists@$W2/models/v2/part/final3/part.json"
PLUS="r2@$V/part_r2.json dpvs@$W1/attack_spe/dpvs/part.json cache@$V/part_cache.json ents@$V/part_ents.json fxgc@$W1/r2_waitdraw/gc/part_fxgc.json $MORE"
L="$PLUS vpregen@$W2/attack_vp/part.json nach@$W2/attack_post/final/part.json fxp@$W2/post/nd/final/part.json mask@$W2/attack_cond/part_cd.json beweg@$W2/attack_cond/live_a.json figs@$W2/attack_order4/final/part.json hud3d@$W2/sim/clear3d/part.json trim@$W2/attack_sprite/part2/part.json schatten@$W2/shadow/mesh/part/final/part.json"

WORDS=@BO3@/build/live/words20.json sh $V22/rec22all.sh t43 $L out=nach_join
python patch/mk20.py ../build/live/t43.json ../build/patch/zm_t43s.elf all7
python patch/mk20.py ../build/live/t43.json ../build/patch/zm_t43.elf hi=d5ee80

export IN=@BO3@/build/patch/zm_t43s.elf
sh make.sh bo3zm120.json zmt43s "Zombies 22 RC1"
