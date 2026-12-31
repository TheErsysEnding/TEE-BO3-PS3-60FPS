cd @BO3_WSL@/build/wf2/attack_nd/img
for f in fxdraw_old fxdraw_new lit_old lit_new; do /usr/local/ps3dev/spu/bin/spu-objdump -b binary -m spu -D --adjust-vma=0x4000 $f.bin | sed -n 's/^ *\([0-9a-f]*\):\t\([0-9a-f ]*\)\t\(.*\)$/\1: \2 \3/p' > $f.txt; done; wc -l *.txt
