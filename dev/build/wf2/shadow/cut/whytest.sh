#!/bin/sh
# whytest.sh list rounds: builds the test version with the log of reasons and shows it
cd @BO3_SH@/build/wf2/shadow/cut; MSYS_NO_PATHCONV=1 wsl -e sh -c "cd @BO3_WSL@/build/wf2/shadow/cut && DEF=-DWHY sh build.sh | head -1" </dev/null; PYTHONIOENCODING=utf8 python mkimg.py why.img rigid | tail -1 && PYTHONIOENCODING=utf8 python mkrun2.py why why.img cut.bin@27000 2>&1 | tail -2; MSYS_NO_PATHCONV=1 wsl -e sh @BO3_WSL@/build/wf2/shadow/cut/run.sh why 23,24 ${1:-70} KEEP=99 LSDUMP=ls.bin </dev/null; python why.py
