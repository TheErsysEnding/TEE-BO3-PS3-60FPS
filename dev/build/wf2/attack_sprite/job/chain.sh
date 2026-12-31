#!/bin/sh
# chain.sh : fx_draw (game / with the 17 words) wrote the sprite list; the sprite job (game / second form) reads it, without and with tables
J=@BO3_WSL@/build/wf2/attack_sprite; W=/tmp/atksprite/job; cd $J/job/run
r() { MEMF=$J/x/$4 INL="$1" $W/$2 @BO3_WSL@/logs/snap/$3/mem.bin $W/$5.out 0 | tail -1 | cut -c1-160; }
A="16b0890 16b0b70 16ac790 36cfaf80 b70cf 16b4890"; C="16b0890 16b09c0 16ac790 36cfaf80 88f4d 16b4890"
echo "fire: game / game list"; r "$A" spold fire m_old.bin c1; echo "game / list of the changed fx_draw"; r "$A" spold fire m_new.bin c2; echo "second form, no tables"; r "$A" s2new fire m_new.bin c3; echo "second form, tables, game list"; r "$A" s2new fire m_oldt.bin c4; echo "second form, tables, list of the changed fx_draw"; r "$A" s2new fire m_newt.bin c5
cmp $W/c1.out $W/c2.out && cmp $W/c1.out $W/c3.out && echo "without tables all the same bytes"; cmp $W/c4.out $W/c5.out && echo "with tables: the same bytes with both lists"; cmp -s $W/c1.out $W/c4.out || echo "(with tables other bytes than without: right)"
echo "r20"; r "$C" spold r20 m_oldc.bin d1; r "$C" s2new r20 m_oldc.bin d2; r "$C" s2new r20 m_newc.bin d3; cmp $W/d2.out $W/d3.out && echo "with tables: the same bytes with both lists"; ls -la $W/c?.out $W/d?.out | cut -c20-90
