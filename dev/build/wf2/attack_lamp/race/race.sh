# race.sh runs [name of a mutant: sed expression in $MUT]
cd @BO3_WSL@/build/wf2/attack_lamp/race || exit 1; mkdir -p /tmp/attack_lamp/race; O=/tmp/attack_lamp/race
gen() { sed -e "s/^#define R(a).*/#define R(a) rr(a)/" -e "s/__asm__ volatile(\"lwsync\" : : : \"memory\");//g" -e "s/^typedef unsigned int u32.*/typedef unsigned short u16;/" -e "s/ look(u32/ klook(u32/" -e "s/!look(/!klook(/" -e "s/__asm__(\"fsel.*;//" ../part/keep.c; }
gen > keep_race.c; gcc -O1 -w -DLK=0x2c9c000 -o $O/race race.c || exit 1
for s in r20 fire; do echo "== $s"; $O/race @BO3_WSL@/logs/snap/$s/mem.bin $1 1; done
i=0; while read -r e; do [ -z "$e" ] && continue; i=$((i+1)); gen | sed -e "$e" > $O/keep_race.c; cmp -s keep_race.c $O/keep_race.c && echo "MUTANT $i HAS NO EFFECT: $e"; cp race.c $O/race_m.c; gcc -O1 -w -DLK=0x2c9c000 -o $O/race_m $O/race_m.c || exit 1; echo "== deliberate mistake $i: $e"; $O/race_m @BO3_WSL@/logs/snap/r20/mem.bin 3000 2 | sed 's/.*not now/not now/' | head -2; done < mutants.txt
