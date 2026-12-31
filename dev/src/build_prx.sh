#!/bin/sh
# builds tee_bo3_prof.sprx (measuring) and tee_bo3_test.sprx (switches the patches of the test EBOOT)
set -e
export CELL_SDK=@SDK@/cell; B=@SDK@/cell/host-win32; O=@BO3@/build
cd "$(dirname "$0")"
one() {
$B/ppu/bin/ppu-lv2-gcc.exe -O2 -Wall -std=gnu99 -fno-builtin -fno-strict-aliasing -mprx $2 -c prof.c -o $O/$1.o
$B/ppu/bin/ppu-lv2-gcc.exe -mprx -nostartfiles -nodefaultlibs $O/$1.o -L @SDK@/cell/target/ppu/lib -llv2_stub -Wl,--strip-unused -o $O/$1.sym.prx
$B/bin/ppu-lv2-prx-strip.exe -s -o $O/$1.prx $O/$1.sym.prx 2>/dev/null || $B/bin/ppu-lv2-prx-strip.exe $O/$1.sym.prx -o $O/$1.prx
$B/bin/make_fself.exe $O/$1.prx $O/tee_bo3_$1.sprx
python - $1 <<PY
import sys; n=sys.argv[1]
d=bytearray(open("@BO3@/build/tee_bo3_%s.sprx"%n,"rb").read()); d[8:10]=b"\\x00\\x04"; open("@BO3@/build/tee_bo3_%s_r4.sprx"%n,"wb").write(d)
PY
}
one prof; one test -DABTEST; one auto -DAUTO; one autos "-DAUTO -DSTANDIN -fno-caller-saves"   # without it this old compiler crashes
ls -la $O/*.sprx
