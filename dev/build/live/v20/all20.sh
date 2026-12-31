#!/bin/sh
# all20.sh out: version 20, all accepted parts (graphics + processor round 2) -> build/live/<out>.json, build/patch/zm_<out>s.elf (measuring layout) and zm_<out>.elf (final layout)
V=@BO3@/build/live/v20; cd @BO3_SH@/src || exit 1; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1 BUILD=bo3zmt26s
python $V/mkparts.py || exit 1
PLUS="r2@$V/part_r2.json dpvs@@BO3@/build/wf1/attack_spe/dpvs/part.json cache@$V/part_cache.json ents@$V/part_ents.json fxgc@@BO3@/build/wf1/r2_waitdraw/gc/part_fxgc.json $MORE" sh rec20gfx.sh $1 || exit 1
python patch/mk20.py ../build/live/$1.json ../build/patch/zm_$1s.elf all7 || exit 1
python patch/mk20.py ../build/live/$1.json ../build/patch/zm_$1.elf hi=d5ee80 || exit 1
