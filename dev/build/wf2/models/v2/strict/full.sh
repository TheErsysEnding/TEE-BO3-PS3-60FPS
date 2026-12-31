#!/bin/sh
# full.sh runs : lists 2 and 13, both snapshots, both picture buffers: alone (program freshly loaded, unknown data watched), switches, full command memory, made-up pictures before; every run is compared with the game's own list
cd @BO3_WSL@/build/wf2/models/v2/strict/run || exit 1; N=${1:-20}
go() { echo "== $*"; s=$1; f=$2; k=$3; n=$4; shift 4; ../spe $s.txt lit $k $f lit_o.img lit_n.img blob.bin@d98000 $n print=4 "$@" 2>&1 | grep -v "write outside of own blocks at\|write outside of own blocks in the game\|pieces \|original errors\|used .* quadwords\|^lit " | cut -c1-330; }
for s in r20c33 fire33; do for f in 0 1; do go $s $f 2,13 $N sw=0x3d vb=1; done; done
for s in r20c33 fire33; do for w in 0 0xd 0x10 0x20 0x3f; do go $s 0 2,13 3 sw=$w count=0x2c9e600 capchk=0; done; done
for u in 0x34c000 0x350000 0x35c000 0x364000 0x368000 0x36c000; do go r20c33 0 2,13 3 sw=0x3d used=$u; done
for p in "0x174000 0" "0x174000 40" "0x2a0000 30" "0x300000 10" "0x340000 0" "0x36c000 56"; do set -- $p; go r20c33 0 2,13 3 sw=0x3d pprev=$1 pnote=$2; done
for b in "50 10" "400 40" "2000 200"; do set -- $b; go r20c33 0 2,13 2 sw=0x3d lat=$1 alat=$2 bw=80; done
