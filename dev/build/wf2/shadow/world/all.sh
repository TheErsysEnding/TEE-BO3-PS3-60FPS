#!/bin/sh
# all.sh: build cut.bin, the changed image and the runner
cd @BO3_SH@/build/wf2/shadow/world; MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/shadow/world/build.sh </dev/null | head -1; PYTHONIOENCODING=utf8 python mkimg.py ${1:-new}.img ${2:-rigid} $3 && PYTHONIOENCODING=utf8 python mkrun2.py ${1:-new} ${1:-new}.img cut.bin@27000 2>&1 | tail -2
