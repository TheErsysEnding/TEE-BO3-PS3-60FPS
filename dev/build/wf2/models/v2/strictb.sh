#!/bin/sh
# strictb.sh runs : the tests of attack_models_b (strict interpreter, his images and scripts, read only) with my filter; the answers go into my folder
D=@BO3_WSL@/build/wf2/attack_models_b/sim; R=@BO3_WSL@/build/wf2/models/v2/run; export BLOB=../../../models/v2/filt/filt.bin; N=${1:-10}
cd $D || exit 1
sh all.sh $N > $R/b_all.txt 2>&1
sh seq.sh $N > $R/b_seq.txt 2>&1
for k in 7 12 16 40 64; do EVK=$k RUNS=1 sh evil.sh 1 3 > $R/b_evil$k.txt 2>&1; done
echo done > $R/b_done.txt
