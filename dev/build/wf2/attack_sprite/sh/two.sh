#!/bin/sh
# two.sh : two jobs with the same program behind each other, the program NOT loaded again (KEEP=1) against loaded again (KEEP=0); memory behind the program as left (BSS=0), poisoned, or zero (BSS=1)
J=@BO3_WSL@/build/wf2/attack_sprite; W=/tmp/atksprite/job; cd $J/job/run
A="16b0890 16b0ab0 16ac790 36cfaf80 b70cf 16b4890"; B="16b0ac0 16b0b60 16ac790 36cfaf80 b70cf 16b4890"; C="16b0890 16b09b0 16ac790 36cfaf80 88f4d 16b4890"
t() { # program snapshot first second name
  for k in 0 1; do KEEP=$k BSS=1 INL="$3" INL2="$4" $W/$1_two @BO3_WSL@/logs/snap/$2/mem.bin $W/two_$k.out 0 > $W/two_$k.txt 2>&1 || { echo "$5 keep $k FAILED"; tail -2 $W/two_$k.txt | cut -c1-300; }; done
  KEEP=1 BSS=0 INL="$3" INL2="$4" $W/$1_two @BO3_WSL@/logs/snap/$2/mem.bin $W/two_2.out 0 > $W/two_2.txt 2>&1 || echo "$5 bss kept FAILED"
  KEEP=1 BSS=0 POISON=1 INL="$3" INL2="$4" $W/$1_two @BO3_WSL@/logs/snap/$2/mem.bin $W/two_3.out 0 > $W/two_3.txt 2>&1 || echo "$5 poisoned FAILED $(tail -1 $W/two_3.txt | cut -c1-200)"
  r=""; for k in 1 2 3; do cmp -s $W/two_0.out $W/two_$k.out && r="$r same" || r="$r DIFFERENT"; done; echo "$5: second job, program kept / memory behind it kept / poisoned:$r | $(grep 'bytes of the program' $W/two_1.txt) | $(tail -1 $W/two_1.txt | cut -c1-140)"; }
t spold fire "$A" "$B" "game's sprite job, fire, A then B"
export MEMF=$J/x/mem2_new_fire.bin
t s2new fire "$A" "$B" "my sprite job with tables, fire, A then B"; t s2new fire "$B" "$A" "my sprite job with tables, fire, B then A"; t s2new fire "$A" "$A" "my sprite job with tables, fire, A twice"
unset MEMF; t s2new fire "$A" "$B" "my sprite job without tables, fire, A then B"
export MEMF=$J/x/mem2_new_r20c.bin; t s2new r20 "$C" "$C" "my sprite job, r20, twice"; unset MEMF
for s in fire r20; do t old $s "" "" "game's effect job, $s, twice"; t fxnew $s "" "" "effect job with the 17 words, $s, twice"; done
