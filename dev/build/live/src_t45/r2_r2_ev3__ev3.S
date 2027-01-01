# ev3: the event of a drawing list is taken back with one call to the system instead of three (main thread / helper, job r_add_draw_calls, about 20 lists per picture)
 .text
 .align 4
# ---- 5d698c "b ev3" (was stdu r1,-128(r1)): wait until the list r3 of the last picture is finished, then make its event "not finished" again.
#      Old: 5d6104 = take one message out of the queue (130, waits if there is none) and send one back for others who wait (138), then empty the queue (133).
#      New: take up to 4 messages at once without waiting (131). 1 to 3 came: the queue is empty now, which is all the old way does. None: not finished yet, old way. 4: empty it (133)
 .set EVT,0x246c8a0
 .globl ev3
ev3: slwi 4,3,4
 slwi 5,3,2
 lis 12,EVT@ha
 add 4,4,5
 addi 12,12,EVT@l
 add 12,12,4
 lwz 0,0(12)                 # made?
 lwz 11,4(12)                # stays set until it is taken back by hand?
 cmpwi 0,0
 cmpwi 1,11,0
 beq 3f
 beq 1,3f
 mflr 0
 std 0,16(1)
 stdu 1,-0x140(1)
 std 3,0x100(1)
 std 12,0x108(1)
 li 0,0
 lwz 3,12(12)
 addi 4,1,0x70               # room for 4 messages of 32 bytes
 stw 0,0xf0(1)
 li 5,4
 addi 6,1,0xf0
 li 11,131
 sc
 lwz 5,0xf0(1)
 cmpwi 3,0
 bne 2f
 cmplwi 1,5,4
 addi 4,5,-1
 cmplwi 4,2
 beq 1,1f
 bgt 2f
 addi 1,1,0x140
 ld 0,16(1)
 li 3,0
 mtlr 0
 blr
1: ld 12,0x108(1)
 li 11,133
 lwz 3,12(12)
 sc
 addi 1,1,0x140
 ld 0,16(1)
 mtlr 0
 blr
2: ld 3,0x100(1)
 addi 1,1,0x140
 ld 0,16(1)
 mtlr 0
3: stdu 1,-128(1)
 b a5d6990
