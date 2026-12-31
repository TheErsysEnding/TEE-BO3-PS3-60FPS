#!/bin/sh
# test20.sh: the part on the program image of version 20 with join, grenze (and sim's counters): reference = the same image without the part; lists 23..30
cd @BO3_SH@/build/wf2/shadow/cut; . ./tests.sh; L=23,24,25,26,27,28,29,30
one() { # base image flags
  cp $1.bin run/$1_ref.img; PYTHONIOENCODING=utf8 python mkrun2.py $1ref $1.bin 2>&1 | grep -v "^$" | tail -1
  PYTHONIOENCODING=utf8 python mkimg.py $1n.img $1.bin rigid lamps $2 | tail -1; PYTHONIOENCODING=utf8 python mkrun2.py $1n $1n.img cut.bin@27000 2>&1 | grep -v "^$" | tail -1
  N=$1ref; r 1 KEEP=0; (cd run/out; for f in $1ref_*_0.bin; do mv -f $f ref_${f#$1ref_}; done)
  N=$1n; r 110 KEEP=30,109 POISON=1 LATE=1 SEED=3; c $1n 0 30,109 | awk '/RESULT|WRONG/ || /round 109/'
  PYTHONIOENCODING=utf8 python - $1n <<'PY'
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow/cut'); n=sys.argv[1]; sys.argv=['x']
from cmpcut import Mem
P='@BO3@/build/wf2/shadow/cut/run/out/'
for t in (29,30):
    a,b=Mem(P+'ref_%d_0.bin'%t),Mem(P+'%s_%d_109.bin'%(n,t)); own=lambda x: 0x2c9e900<=x<0x2c9e980; ka={k:v for k,v in a.P.items() if not own(k)}; kb={k:v for k,v in b.P.items() if not own(k)}; print('  depth pass list %d: %d blocks of 16 bytes written, equal: %s'%(t,len(ka),ka==kb))
PY
}
one ${1:-base30} ""
