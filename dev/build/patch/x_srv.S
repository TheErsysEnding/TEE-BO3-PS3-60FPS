# Look-ahead for the game server: in every one of its steps it walks several times through all its objects (848 bytes each, up to
# 1024) and asks each one whether it is in use (byte 467, bit 0x40). The answer mostly has to come from the memory.
# Now the line with this byte is asked for early, and for objects in use also the lines that are read next.
 .text
 .align 4
.set KF,16                      # flags so many objects ahead
.set KD,2                       # the rest
.macro ENTS b,d,back,o1,o2=-1,o3=-1,o4=-1,o5=-1
 li 11,467+848*(KD+KF)
 dcbt \b,11
 lbz 12,467+848*KD(\b)
 andi. 12,12,0x40
 beq 1f
 li 11,\o1+848*KD
 dcbt \b,11
 .if \o2+1
 li 11,\o2+848*KD
 dcbt \b,11
 .endif
 .if \o3+1
 li 11,\o3+848*KD
 dcbt \b,11
 .endif
 .if \o4+1
 li 11,\o4+848*KD
 dcbt \b,11
 .endif
 .if \o5+1
 li 11,\o5+848*KD
 dcbt \b,11
 .endif
1: lbz \d,467(\b)
 b \back
.endm
 .globl l_3285
l_3285: ENTS 30,4,a3285ec,0
 .globl l_3288
l_3288: ENTS 31,5,a328840,8,276,359,528,712
 .globl l_3289
l_3289: ENTS 31,5,a3288a0,8,276,359,528,712
 .globl l_3270
l_3270: ENTS 28,4,a3270e8,516,0
 .globl l_3271
l_3271: ENTS 28,3,a32716c,516
