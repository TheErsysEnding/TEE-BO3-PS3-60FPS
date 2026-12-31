cd @BO3@/build/wf2/order/stamp; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; S=@BO3@/build/wf2/order/stamp/out
s=${SEED:-300}
run() { s=$((s+1)); echo "=== COND=$COND $* seed=$s"; timeout 500 python t_stamp.py $* seed=$s 2>&1 | grep 'WRONG\|trials\|STAMP\|Error\|SIMUL\|behind a figure' | tail -6 | cut -c1-420; }
unset COND
run r20 n=${N:-6} skinbin=$S/skin_v5sim.bin
run fire cur n=${N:-6} skinbin=$S/skin_v5sim.bin late=bones
export COND=1
run r20 cur n=${N:-6} skinbin=$S/skin_v5sim.bin late=bones xearly=1
run fire n=${N:-6} skinbin=$S/skin_v5sim.bin mode=4 more=40
unset COND
run r20 n=${N:-6} skin=3 lit=3 cull=3 skinbin=$S/skin_v3.bin late=bones
run fire n=${N:-6} skin=3 lit=3 cull=3 skinbin=$S/skin_v3.bin
date +%H:%M:%S
