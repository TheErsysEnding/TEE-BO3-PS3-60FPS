#!/bin/sh
# new4.sh : all tests of the new filter in one go (run/new.bin)
cd @BO3_WSL@/build/wf2/attack_models_b/sim || exit 1; export BLOB=new.bin
sh new1.sh 20 4 >/dev/null 2>&1
sh sw.sh 4 > run/new_sw.txt 2>&1
N=6 sh seq.sh > run/new_seq.txt 2>&1
EVK=3 RUNS=3 NF=0 sh evil.sh 1 10 > run/new_evil_a.txt 2>&1
EVK=12 RUNS=3 sh evil.sh 1 10 > run/new_evil_c.txt 2>&1
EVK=16 RUNS=3 sh evil.sh 1 2 > run/new_evil_k.txt 2>&1
EVK=40 RUNS=3 sh evil.sh 3 7 > run/new_evil_n.txt 2>&1
EVK=64 RUNS=3 sh evil.sh 3 7 > run/new_evil_f.txt 2>&1
sh fullo.sh 4 > run/new_fullo.txt 2>&1
sh deep.sh new.bin 3 > run/new_deep.txt 2>&1
MUT="clean g_clean g_over_clean g_call_clean g_dead_clean g_far_clean g_deep_clean $(cat ../filt/mut2/list.txt)" sh mut2.sh 6 > run/mut2.txt 2>&1
cd run; : > new_sh.txt; for s in fire33 r20c33; do for f in 0 1; do ../spe $s.txt depth 23,24,25,26,27,28 $f depth_o.img depth_n.img new.bin@d98000 8 print=2 2>&1 | sed "s/^/$s /" >> new_sh.txt; done; done
cd ../../lit2 && BLOB=lit.bin sh lt.sh 20 > run/lt.txt 2>&1
cd ../v4 && sh v4.sh 6 > run/v4b.txt 2>&1; SC='r20v4L1 firev4L1 r20v4L2 firev4L2' sh v4.sh 4 > run/v4c.txt 2>&1
echo finished
