#!/bin/sh
W=/tmp/atksprite/job; cd @BO3_WSL@/build/wf2/attack_sprite/job/run
A="16b0890 16b0ab0 16ac790 36cfaf80 b70cf 16b4890"; B="16b0ac0 16b0b60 16ac790 36cfaf80 b70cf 16b4890"
for k in A B; do eval P=\$$k; DMA=1 INL="$P" $W/spold @BO3_WSL@/logs/snap/fire/mem.bin $W/x.out 0 | grep "MFC" | cut -d' ' -f3- | sort | uniq -c | sort -k5; done > ../../x/dma_fire.txt
