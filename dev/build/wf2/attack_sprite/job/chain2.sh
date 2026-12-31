#!/bin/sh
J=@BO3_WSL@/build/wf2/attack_sprite; W=/tmp/atksprite/job; cd $J/job/run
r() { MEMF=$J/x/$4 INL="$1" $W/$2 @BO3_WSL@/logs/snap/$3/mem.bin $W/$5.out 0 | tail -1 | cut -c1-160; }
A="16b0890 16b0ab0 16ac790 36cfaf80 b70cf 16b4890"; B="16b0ac0 16b0b60 16ac790 36cfaf80 b70cf 16b4890"
for k in A B; do eval P=\$$k; echo "job $k"; r "$P" spold fire m_old.bin c1; r "$P" spold fire m_new.bin c2; r "$P" s2new fire m_new.bin c3; r "$P" s2new fire m_oldt.bin c4; r "$P" s2new fire m_newt.bin c5
cmp $W/c1.out $W/c2.out && cmp $W/c1.out $W/c3.out && echo "without tables all the same bytes"; cmp $W/c4.out $W/c5.out && echo "with tables: the same bytes with both lists"; cmp -s $W/c1.out $W/c4.out || echo "(with tables other bytes than without)"; done
