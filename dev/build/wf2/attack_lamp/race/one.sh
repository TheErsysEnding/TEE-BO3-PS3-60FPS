cd @BO3_WSL@/build/wf2/attack_lamp/race || exit 1; O=/tmp/attack_lamp/race; gcc -O1 -w -DLK=0x2c9c000 -o $O/race race.c || exit 1; $O/race @BO3_WSL@/logs/snap/$1/mem.bin $2 $3
