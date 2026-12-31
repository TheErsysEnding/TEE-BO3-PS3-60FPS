cd @BO3@/build/wf2/attack_lamp || exit 1; export BUILD=bo3zmt35s PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; O=out_new_a.txt; : > $O; export KDIR=@BO3@/build/wf2/attack_lamp/part2/
r() { echo "=== $*" >> $O; "$@" >> $O 2>&1; echo "(exit $? $(date +%H:%M))" >> $O; }
md5sum part2/keep.bin part2/keep.c part2/keep.S >> $O
r python -u t_mut.py r20
r python -u t_fix.py
r python -u cost.py
