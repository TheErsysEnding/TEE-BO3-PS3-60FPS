#!/bin/sh
set -e
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1 BUILD=bo3zmt26s
V=@BO3@/build/live/v20
V21=@BO3@/build/live/v21
V22=@BO3@/build/live/v22
V23=@BO3@/build/live/v23
V24=@BO3@/build/live/v24
W1=@BO3@/build/wf1
W2=@BO3@/build/wf2

cd @BO3_SH@/src

MORE="spefx@$W1/spe_fx/final2/part.json phys@$W1/spe_phys/final/part.json collnew@$V22/part_coll.json fxspu@$V22/part_fxspu.json drawcache@$W1/spe_draw/cache/part.json shcopy@$W1/spe_draw/shpatch/part.json rays@$V/part_rays.json np2@$V/part_np2.json v21@$V21/part_v21.json anw@$V23/part_anw.json pmkn@$V24/part_pmkn.json near@$W2/sim/near/part.json lamps@$W2/attack_lamp/part/final/part.json fxl@$W2/fx/lit/pc/part/part_marks_nd.json ilists@$W2/models/v2/part/final3/part.json"
PLUS="r2@$V/part_r2.json dpvs@$W1/attack_spe/dpvs/part.json cache@$V/part_cache.json ents@$V/part_ents.json fxgc@$W1/r2_waitdraw/gc/part_fxgc.json $MORE"
L="$PLUS vpregen@$W2/attack_vp/part.json nach@$W2/attack_post/final/part.json glow1@$W2/attack_rep/glow1/final/part.json down@$W2/post/down/part.json rep@$W2/attack_rep/final/part.json fxp@$W2/post/nd/final/part.json mask@$W2/attack_cond/part_cd.json beweg@$W2/attack_cond/live_a.json figs@$W2/attack_order4/final/part.json hud3d@$W2/sim/clear3d/part.json trim@$W2/attack_sprite/part2/part.json schatten@$W2/shadow/mesh/part/final/part.json"

WORDS=@BO3@/build/live/words20.json sh $V22/rec22all.sh t45 $L out=nach_join
python patch/mk20.py ../build/live/t45.json ../build/patch/zm_t45s.elf all7
python patch/mk20.py ../build/live/t45.json ../build/patch/zm_t45.elf hi=d77300

export IN=@BO3@/build/patch/zm_t45.elf
sh make.sh bo3zm120.json zmt45s "Zombies24RC1"
