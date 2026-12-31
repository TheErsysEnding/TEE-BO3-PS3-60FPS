#!/bin/sh
# dis.sh: disassembly of img/*.bin with local store addresses (image offset + 4000)
cd @BO3_WSL@/build/wf2/attack_models_b/img || exit 1
for f in "$@"; do /usr/local/ps3dev/spu/bin/spu-objdump -D -b binary -m spu -EB --adjust-vma=0x4000 $f.bin | awk '/^ *[0-9a-f]+:\t/{a=$1; sub(":","",a); n=""; for(i=6;i<=NF;i++) n=n" "$i; print a n}' > $f.txt; done
