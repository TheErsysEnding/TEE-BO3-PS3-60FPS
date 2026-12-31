cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
sh build_dep2.sh || exit 1
M=@BO3_WSL@/logs/snap/r20/mem.bin
for C in 14c000 372000 375b00 375b04 376000 380000; do POKE=1a71668=$C ONCE=1 /tmp/attack_lamp/dep2 $M 1b7ef40 25 /dev/null; done
