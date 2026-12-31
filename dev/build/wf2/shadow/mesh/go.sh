#!/bin/sh
# go.sh name [rounds lists ENV...]: sources -> program -> image -> runner -> run
cd @BO3_SH@/build/wf2/shadow/mesh; export PYTHONIOENCODING=utf8 OPENBLAS_NUM_THREADS=1; N=$1; shift
python edit1.py && python edit2.py || exit 1; for e in edit3.py edit4.py; do [ -f $e ] && { python $e || exit 1; }; done
rm -f cut.bin; HEADL=${HEADL:-12} sh all.sh $N rigid lamps 2>&1 | grep -v "nicht nachgebaut" | cut -c1-200
[ -n "$1" ] && { K=$1; L=$2; shift 2; MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/shadow/mesh/run.sh $N $L $K "$@" </dev/null 2>&1 | tail -${TAIL:-8} | cut -c1-520; }
exit 0
