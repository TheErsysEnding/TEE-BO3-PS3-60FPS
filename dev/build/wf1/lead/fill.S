# fill.S: the animation time of all objects (16b87c) runs while the main thread waits for the SPE jobs of the physics, instead of behind it.
# Order of the picture in 16dee0:  6753ac physics (starts SPE jobs, sleeps) ... 16b87c animation time (only call, 16e7a8) ... 96d90 figures
# places: 6753ac "stdu r1,-128(r1)" -> "b fi_phys";  5934ec "stdu r1,-112(r1)" -> "b fi_wait";  16b87c -> "b fi_anim"
# ANIMF = function that does the animation time (the new one or the original behind its first instruction)
# FILLW: +0 switch, +4 r13 of the thread that is inside of the physics of a picture, +8 client, +12 done, +16 time of the picture (cg +0x8eb8c) it was done for
 .machine ppc64
 .text
 .globl fi_phys
fi_phys:
 lis 11,FILLW@ha
 lwz 12,FILLW@l(11)
 cmplwi 30,3                       # r30 = client in 16dee0, the only caller
 cmpwi 6,12,0
 bgt- .Lp
 beq- 6,.Lp
 mflr 0
 std 0,16(1)
 stdu 1,-128(1)
 stw 30,FILLW+8@l(11)
 stw 13,FILLW+4@l(11)
 bl .Lp
 lis 11,FILLW@ha
 li 12,0
 stw 12,FILLW+4@l(11)
 addi 1,1,128
 ld 0,16(1)
 mtlr 0
 blr
.Lp: stdu 1,-128(1)
 b a6753b0
 .globl fi_wait
fi_wait:
 lis 11,FILLW@ha
 lwz 12,FILLW+4@l(11)
 cmplw 12,13                       # only the thread of the picture, only once
 bne+ .Lw
 mflr 0
 std 0,16(1)
 stdu 1,-128(1)
 lis 10,0xf373f4@ha
 lwz 10,0xf373f4@l(10)
 li 12,0
 lis 9,0x8eb8c@ha
 stw 12,FILLW+4@l(11)
 add 10,10,9
 lwz 10,0x8eb8c@l(10)
 li 12,1
 lwz 3,FILLW+8@l(11)
 stw 10,FILLW+16@l(11)
 stw 12,FILLW+12@l(11)
 bl .Lgo
 addi 1,1,128
 ld 0,16(1)
 mtlr 0
.Lw: stdu 1,-112(1)
 b a5934f0
 .globl fi_anim
fi_anim:
 lis 11,FILLW@ha
 lwz 12,FILLW+12@l(11)
 cmpwi 12,0
 beq+ .Lgo
 lis 10,0xf373f4@ha
 lwz 10,0xf373f4@l(10)
 li 12,0
 lis 9,0x8eb8c@ha
 stw 12,FILLW+12@l(11)
 add 10,10,9
 lwz 0,FILLW+16@l(11)
 lwz 10,0x8eb8c@l(10)
 cmplw 0,10
 beqlr+
.Lgo: b .anim_all
