#!/bin/sh
# mk.sh : build filt.c for the SPE and translate it for the PC (started from Git Bash)
cd @BO3_SH@/build/wf2/models/v2 && rm -f filt/filt.bin && MSYS_NO_PATHCONV=1 wsl -e sh -c "OPT=${OPT:-O2} DEF='$DEF' sh @BO3_WSL@/build/wf2/models/v2/filt/build.sh" </dev/null 2>&1 | grep -E "error|warning|_end|filt.bin|too large" 
[ -f filt/filt.bin ] || exit 1
PYTHONIOENCODING=utf8 python spu/spusim.py spu/filt.c @BO3@/build/wf2/models/v2/filt/filt.bin@27000 && MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/models/v2/spu/mk.sh filt </dev/null
