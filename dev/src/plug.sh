#!/bin/sh
# plug.sh: builds and signs only the remote control plugin, decrypts it again for comparison and copies it to PS3/dev_hdd0-tmp
set -e
S=@BO3@/src; B=@BO3@/build; P=@BO3@/PS3; cd $S
(sh build_prx.sh 2>&1 | grep -iE "warn|error|undefined" || true)
cp $B/auto.prx $B/sign/auto.prx
MSYS_NO_PATHCONV=1 timeout 60 wsl -e sh -c "cd @BO3_WSL@/build; /usr/local/ps3dev/bin/make_self sign/auto.prx sign/auto.sprx" </dev/null >/dev/null 2>&1
cp $B/sign/auto.sprx $B/sign/dec/; rm -f $B/sign/dec/auto.prx $B/sign/dec/auto.elf; tasklist | grep -qi rpcs3 && { echo "RPCS3 belegt, nicht entschluesselt"; exit 1; }
(cd @RPCS3_SH@; timeout 9 ./rpcs3.exe --decrypt "$B/sign/dec/auto.sprx" </dev/null >/dev/null 2>&1 || true)
python $S/signcheck.py auto
cp $B/tee_bo3_auto.sprx $P/dev_hdd0-tmp/tee_bo3_auto.sprx; cp $B/sign/auto.sprx $P/dev_hdd0-tmp/tee_bo3_auto_r4.sprx
sha256sum $P/dev_hdd0-tmp/*auto*
