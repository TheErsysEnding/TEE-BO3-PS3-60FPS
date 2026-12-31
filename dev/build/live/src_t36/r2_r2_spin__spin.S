# spin: two short locks are looked at again for some microseconds before the thread sleeps 50 us
 .text
 .align 4
# ---- 282acc "bl sp_fx" and 633c88 "bl sp_tr" (were bl 5d60e0 = sleep 50 us): two short locks (order of new effects, animation tree). Look again for some microseconds before sleeping
 .ifndef SPN
 .set SPN,300                # about 10 us
 .endif
 .globl sp_fx
sp_fx: li 0,SPN
 mtctr 0
1: lwz 0,0(29)               # number whose turn it is
 cmpw 0,30
 beqlr
 or 31,31,31                 # db16cyc: the other thread gets the core
 or 31,31,31
 or 31,31,31
 or 31,31,31
 bdnz 1b
 b a5d60e0
 .globl sp_tr
sp_tr: li 0,SPN
 mtctr 0
1: lwz 0,0(31)               # 0 = free
 cmpwi 0,0
 beqlr
 or 31,31,31
 or 31,31,31
 or 31,31,31
 or 31,31,31
 bdnz 1b
 b a5d60e0
