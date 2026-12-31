# all.sh: all tests of the part, one after the other (one process at a time); results in out_all.txt
cd @BO3@/build/wf2/attack_lamp || exit 1; export BUILD=bo3zmt35s PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; O=out_all.txt; : > $O
r() { echo "=== $*" >> $O; "$@" >> $O 2>&1; echo "($(date +%H:%M))" >> $O; }
md5sum part/keep.bin part/keep.c part/keep.S >> $O
r python -u t_fix.py
r python -u t_words.py
r python -u t_rand.py 3000 3 wild
r python -u t_rand.py 8000 4 calm
FAST=1 r python -u t_list.py fire
r python -u cost.py
r python -u t_mut.py r20
