#!/bin/sh
# fxd.sh : the job fx_draw (the game's = old, with the 17 words = fxnew) on the lists of the memory copies, without and with the tables of the sprite borders (second form) in the element definitions
J=@BO3_WSL@/build/wf2/attack_sprite; W=/tmp/atksprite/job; cd $J/job/run
r() { $W/$1 @BO3_WSL@/logs/snap/$2/mem.bin $W/$3.out 0 | tail -1 | cut -c1-200; }
for s in fire r20; do r old $s o_$s; r fxnew $s n_$s; done
export MEMF=$J/x/mem2_new_fire.bin
for s in fire r20; do r old $s ot_$s; r fxnew $s nt_$s; cmp $W/o_$s.out $W/ot_$s.out && cmp $W/n_$s.out $W/nt_$s.out && echo "$s: fx_draw writes the same bytes with the tables of the sprite borders"; cp $W/o_$s.out $J/x/old_$s.out; cp $W/n_$s.out $J/x/new_$s.out; done
unset MEMF; for s in fire r20; do DMA=1 $W/fxnew @BO3_WSL@/logs/snap/$s/mem.bin $W/x.out 0 | grep "MFC 4[0-7]" | cut -d' ' -f3- > $J/x/dma_fxd_$s.txt; done
