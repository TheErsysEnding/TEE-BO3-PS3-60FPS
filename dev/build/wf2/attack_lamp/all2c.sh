cd @BO3@/build/wf2/attack_lamp || exit 1; export BUILD=bo3zmt35s PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; O=out_new_c.txt; : > $O; export KDIR=@BO3@/build/wf2/attack_lamp/part2/
r() { echo "=== $*" >> $O; "$@" >> $O 2>&1; echo "(exit $? $(date +%H:%M))" >> $O; }
while ps -ef | grep -q "[a]ll2a.sh"; do sleep 2; done
md5sum part2/keep.bin >> $O
r python -u t_mut.py r20
