#!/bin/sh
# auto.sh: tests of the switch bit 40 (only when the chip is late): autot.py = all jobs with different numbers of idle pictures, t_late.py = the function of the drawing thread. run/auto_ok when both are right
cd @BO3_SH@/build/wf2/models/v2 || exit 1; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; rm -f run/auto_ok
python autot.py > run/auto.txt 2>&1; python late/t_late.py > run/late.txt 2>&1
if tail -1 run/auto.txt | grep -q "^cases 224 wrong 0" && tail -1 run/late.txt | grep -q "^cases 6096 wrong 0"; then date > run/auto_ok; echo ALL RIGHT; else echo NOT RIGHT; fi
tail -1 run/auto.txt; tail -1 run/late.txt
