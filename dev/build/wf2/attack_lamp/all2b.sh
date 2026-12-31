cd @BO3@/build/wf2/attack_lamp || exit 1; export BUILD=bo3zmt35s PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; O=out_new_b.txt; : > $O; export KDIR=@BO3@/build/wf2/attack_lamp/part2/
r() { echo "=== $*" >> $O; "$@" >> $O 2>&1; echo "(exit $? $(date +%H:%M))" >> $O; }
md5sum part2/keep.bin >> $O
FAST=1 r python -u t_list.py fire
r python -u t_rand.py 8000 12 calm
r python -u t_rand.py 3000 11 wild
r python -u t_words.py
