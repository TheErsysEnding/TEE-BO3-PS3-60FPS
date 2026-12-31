#!/bin/sh
# ring.sh: test version with a very small ring (128 KB per pool instead of 512): lists are thrown away all the time
cd @BO3_SH@/build/wf2/shadow/cut; D="-DSTART=0x20000 -DSAFE=3000"; MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/build/wf2/shadow/cut && DEF='$D' sh build.sh | head -1" </dev/null; PYTHONIOENCODING=utf8 python mkimg.py ring.img rigid lamps | tail -1; SIMDEF="-DSTART=0x20000" PYTHONIOENCODING=utf8 python mkrun2.py ring ring.img cut.bin@27000 2>&1 | tail -2; cp cut.bin ring.bin
