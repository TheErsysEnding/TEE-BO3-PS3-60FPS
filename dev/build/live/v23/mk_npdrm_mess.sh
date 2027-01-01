#!/bin/sh
set -e
B=@BO3@/build
mkdir -p "$B/sign/npdrm_tmp"
cp "$B/bo3zmt44s.elf" "$B/sign/zmt44m.elf"
cp "$B/bo3zmt44s.elf" "$B/sign/npdrm_tmp/in.elf"
MSYS_NO_PATHCONV=1 timeout 60 wsl -e sh -c "cd @BO3_WSL@/build/sign/npdrm_tmp && /usr/local/ps3dev/bin/make_self_npdrm in.elf EBOOT.BIN EP0002-BLES02166_00-BLACKOPS3TU50000" </dev/null >/dev/null 2>&1
cp "$B/sign/npdrm_tmp/EBOOT.BIN" "$B/sign/zmt44m.self"
cp "$B/sign/zmt44m.self" "$B/sign/dec/"
rm -f "$B/sign/dec/zmt44m.elf"
(cd @RPCS3_SH@ && timeout 9 ./rpcs3.exe --decrypt "$B/sign/dec/zmt44m.self" </dev/null >/dev/null 2>&1 || true)
python @BO3@/src/signcheck.py zmt44m
mkdir -p "@BO3@/PS3/Zombies 23 NPDRM Mess-EBOOT"
cp "$B/sign/zmt44m.self" "@BO3@/PS3/Zombies 23 NPDRM Mess-EBOOT/EBOOT.BIN"
sha256sum "@BO3@/PS3/Zombies 23 NPDRM Mess-EBOOT/EBOOT.BIN"
ls -la "@BO3@/PS3/Zombies 23 NPDRM Mess-EBOOT"
