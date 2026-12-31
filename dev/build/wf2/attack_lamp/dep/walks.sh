cd @BO3_WSL@/build/wf2/attack_lamp/dep || exit 1
for L in 25 26 27 28; do ONCE=1 WALK=walk_fire_$L.txt /tmp/attack_lamp/dep2 @BO3_WSL@/logs/snap/fire/mem.bin 1b7e510 $L /dev/null; done
