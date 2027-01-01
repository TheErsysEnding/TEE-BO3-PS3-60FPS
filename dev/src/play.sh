#!/bin/sh
# play.sh in.elf name "Folder title": signs a patched NPDRM EBOOT (type=0x8, BLES02166, skips t7zm.sprx, no measuring tools), decrypts it again and compares, boots it in RPCS3 without game data, copies it to PS3/
set -e
S=@BO3@/src; B=@BO3@/build; T=$B/test; cd $S
grep -c tee_bo3 "$1" && { echo "Messwerkzeug drin"; exit 1; } || true
cp "$1" $B/sign/$2.elf
python -c "import sys,struct; sys.path.insert(0,'@BO3@/src'); from elfppc import Elf; p='@BO3@/build/sign/$2.elf'; e=Elf(p); o=e.o(0x7c80b0); w=e.u(0x7c80b0); assert w in (0x3c6000b3,0x4800006c), hex(w); d=bytearray(e.f); struct.pack_into('>I',d,o,0x4800006c); open(p,'wb').write(d)"
mkdir -p $B/sign/npdrm_tmp
cp $B/sign/$2.elf $B/sign/npdrm_tmp/in.elf
MSYS_NO_PATHCONV=1 timeout 60 wsl -e sh -c "cd @BO3_WSL@/build/sign/npdrm_tmp; /usr/local/ps3dev/bin/make_self_npdrm in.elf EBOOT.BIN EP0002-BLES02166_00-BLACKOPS3TU50000" </dev/null >/dev/null 2>&1
cp $B/sign/npdrm_tmp/EBOOT.BIN $B/sign/$2.self
tasklist | grep -qi rpcs3 && { echo "RPCS3 belegt"; exit 1; }
cp $B/sign/$2.self $B/sign/dec/; rm -f $B/sign/dec/$2.elf; (cd @RPCS3_SH@; timeout 9 ./rpcs3.exe --decrypt "$B/sign/dec/$2.self" </dev/null >/dev/null 2>&1 || true); python $S/signcheck.py $2
cp $B/sign/$2.self $T/bo3/USRDIR/EBOOT.BIN; sh $S/test/bo3.sh 12 4 </dev/null 2>&1 | cut -c1-200 | head -14 || true
P=@BO3@/PS3; mkdir -p "$P/$3"; cp $B/sign/$2.self "$P/$3/EBOOT.BIN"; sha256sum "$P/$3/EBOOT.BIN"; ls -la "$P/$3"
