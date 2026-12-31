cd @BO3@/build/wf2/order/stamp; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; S=@BO3@/build/wf2/order/stamp/out
for k in m2 m3; do echo "=== wrong program $k"; timeout 300 python t_stamp.py r20 n=3 seed=11 late=bones skinbin=$S/skin_$k.bin 2>&1 | grep 'WRONG\|STAMP\|SIMUL\|Error' | tail -4 | cut -c1-330; done
SEED=700 N=30 sh t.sh
