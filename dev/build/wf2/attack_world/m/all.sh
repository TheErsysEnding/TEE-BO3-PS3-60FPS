#!/bin/sh
# all.sh: build cut.bin, the changed image and the runner
cd @BO3_SH@/build/wf2/attack_world/m; MSYS_NO_PATHCONV=1 wsl -e sh -c "DEF='$DEF' sh @BO3_WSL@/build/wf2/attack_world/m/build.sh" </dev/null 2>&1 | head -${HEADL:-1}; PYTHONIOENCODING=utf8 python mkimg.py ${1:-new}.img ${2:-rigid} $3 && PYTHONIOENCODING=utf8 python mkrun2.py ${1:-new} ${1:-new}.img cut.bin@27000 2>&1 | tail -2
