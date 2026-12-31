cd @BO3_WSL@/build/wf2/attack_lamp/race || exit 1; O=/tmp/attack_lamp/race; mkdir -p $O
sed -e "s/^#define R(a).*/#define R(a) rr(a)/" -e "s/__asm__ volatile(\"lwsync\" : : : \"memory\");//g" -e "s/^typedef unsigned int u32.*/typedef unsigned short u16;/" -e "s/ look(u32/ klook(u32/" -e "s/!look(/!klook(/" -e "s/__asm__(\"fsel.*;//" ${KEEPC:-../part/keep.c} > keep_race.c; gcc -O1 -w -DLK=0x2c9c000 -o $O/real real.c || exit 1
D=@BO3_WSL@/build/wf2/shadow/mesh/run/out; S=$1; shift; F=; for x in "$@"; do F="$F $D/$x"; done; $O/real @BO3_WSL@/logs/snap/$S/mem.bin $F
