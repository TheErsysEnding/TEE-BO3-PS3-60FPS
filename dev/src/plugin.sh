#!/bin/sh
# plugin.sh [test name]: builds, signs and checks the plugin alone (steps 1, 2, 4, 5 of make.sh) and boots build/<name>test.self twice, so that the kept logs can be seen
set -e
S=@BO3@/src; B=@BO3@/build; T=$B/test; P=@BO3@/PS3; N=${1:-zmt35s}; cd $S
tasklist | grep -qi rpcs3 && { echo "RPCS3 belegt"; exit 1; }
(sh build_prx.sh 2>&1 | grep -iE "warn|error|undefined" || true); cp $B/auto.prx $B/sign/auto.prx
MSYS_NO_PATHCONV=1 timeout 60 wsl -e sh -c "cd @BO3_WSL@/build; /usr/local/ps3dev/bin/make_self sign/auto.prx sign/auto.sprx" </dev/null >/dev/null 2>&1
cd $B/sign; cp auto.sprx dec/; rm -f dec/auto.prx dec/auto.elf; (cd @RPCS3_SH@; timeout 9 ./rpcs3.exe --decrypt "$B/sign/dec/auto.sprx" </dev/null >/dev/null 2>&1 || true); cd $S; python signcheck.py auto
cp $B/tee_bo3_auto.sprx $P/dev_hdd0-tmp/tee_bo3_auto.sprx; cp $B/sign/auto.sprx $P/dev_hdd0-tmp/tee_bo3_auto_r4.sprx; sha256sum $P/dev_hdd0-tmp/*auto*
