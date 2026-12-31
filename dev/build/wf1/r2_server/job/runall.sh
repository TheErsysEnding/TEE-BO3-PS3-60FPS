#!/bin/sh
# runs the tests of all forms one after the other
cd @BO3_SH@/build/wf1/r2_server/job
export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1 PYTHONUNBUFFERED=1
python gen.py vb.S pf=1 rd=1 grp=1 ovl=0; python gen.py vc.S pf=3 rd=1 grp=1 ovl=0; python gen.py vd.S pf=3 rd=1 grp=1 ovl=1; python gen.py ve.S pf=0 rd=1 grp=1 ovl=0
for v in ${1:-vd vc vb ve}; do SRC=@BO3@/build/wf1/r2_server/job/$v.S timeout 900 python t_job.py ${2:-160} > log_$v.txt 2>&1; done
