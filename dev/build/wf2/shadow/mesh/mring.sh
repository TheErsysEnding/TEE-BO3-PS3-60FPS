#!/bin/sh
# mring.sh: test version with a very small ring (192 KB per pool, 96 KB in front of the writing position never read): lists are thrown away all the time
cd @BO3_SH@/build/wf2/shadow/mesh; export PYTHONIOENCODING=utf8; cp cut.bin cut.keep; D="-DSTART=0x30000 -DSAFE=2048"
MSYS_NO_PATHCONV=1 wsl -e sh -c "DEF='$D' sh @BO3_WSL@/build/wf2/shadow/mesh/build.sh" </dev/null 2>&1 | head -3 | cut -c1-200; python mkimg.py ring.img rigid lamps | tail -1 | cut -c1-200; SIMDEF="-DSTART=0x30000" python mkrun2.py ring ring.img cut.bin@27000 2>&1 | tail -1; cp cut.bin ring.bin; cp cut.keep cut.bin
