#!/bin/sh
# play.sh in.elf name "Folder title": signs a patched EBOOT without measuring tools, decrypts it again and compares, boots it in RPCS3 without game data, copies it to PS3/
set -e
S=@BO3@/src; B=@BO3@/build; T=$B/test; cd $S
grep -c tee_bo3 "$1" && { echo "Messwerkzeug drin"; exit 1; } || true
cp "$1" $B/sign/$2.elf
MSYS_NO_PATHCONV=1 timeout 60 wsl -e sh -c "cd @BO3_WSL@/build/sign; /usr/local/ps3dev/bin/make_self $2.elf $2.self" </dev/null >/dev/null 2>&1
tasklist | grep -qi rpcs3 && { echo "RPCS3 belegt"; exit 1; }
cp $B/sign/$2.self $B/sign/dec/; rm -f $B/sign/dec/$2.elf; (cd @RPCS3_SH@; timeout 9 ./rpcs3.exe --decrypt "$B/sign/dec/$2.self" </dev/null >/dev/null 2>&1 || true); python $S/signcheck.py $2
cp $B/sign/$2.self $T/bo3/USRDIR/EBOOT.BIN; sh $S/test/bo3.sh 12 4 </dev/null 2>&1 | cut -c1-200 | head -14 || true
P=@BO3@/PS3; mkdir -p "$P/$3"; cp $B/sign/$2.self "$P/$3/EBOOT.BIN"; sha256sum "$P/$3/EBOOT.BIN"; ls -la "$P/$3"
