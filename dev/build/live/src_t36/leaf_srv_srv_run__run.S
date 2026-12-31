# Server frame, loop over all objects that lets each of them do its work of the frame (328824..3288dc in 328340).
# The old loop calls 327d3c and 326e60 for each of about 750 objects.  Seven of eight objects have nothing to do:
# they only get the number of the frame (+528) and three bytes (+276) are set.  To find that out some 25 fields are
# read that are spread over the whole object (848 bytes, 6 lines), one wait for the memory after the other.
# Here the lines are requested two objects ahead and all questions are asked at once.  When any answer is not the
# usual one the object goes the old way (327d3c, 326e60).
#
# Entry: b sr_run at 328824.  Exit: 3288e0.  r24 = 0, r25 = objects (17bb2e8), r26 = level (1744a00) are kept.
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12; .set r13,13
.set r14,14; .set r15,15; .set r16,16; .set r17,17; .set r18,18; .set r19,19; .set r20,20; .set r21,21; .set r22,22; .set r23,23; .set r24,24; .set r25,25; .set r26,26
.set r27,27; .set r28,28; .set r29,29; .set r30,30; .set r31,31
.set FR,256
.set STEP,848
.ifndef D2
.set D1,5                       # flags of the object are requested so many objects ahead
.set D2,2                       # everything else (only for objects in use)
.endif

 .text
 .align 4
 .globl sr_run
# asks for the lines of the objects ahead of r31
.macro AHEAD
 lwz r4,D2*STEP+464(r31)
 dcbt r31,r14                   # +464 (in use?), D1 ahead
 andi. r0,r4,0x40
 beq 77f
 addi r5,r31,D2*STEP
 dcbt r31,r21                   # +0
 dcbt r5,r15                    # +48
 dcbt r5,r16                    # +276
 dcbt r5,r17                    # +359
 dcbt r5,r18                    # +567
 dcbt r5,r19                    # +692
 dcbt r5,r20                    # +723
77:
.endm
# what may change while an old function runs: number of objects, number and time of the frame, answer function of the engine
.macro STATE
 lwz r5,-28636(r13)
 lwz r28,2408(r26)
 lwz r29,12(r22)                # r22 = level for the first list, level + 20 for the second (count at +12 / +32)
 lwz r5,80(r5)
 lwz r27,2412(r26)
 add r29,r29,r11
 xor r23,r5,r12                 # 0 = the known function 2aef60: "nothing to think" for all kinds but 15 and 18
.endm
sr_run:
 stdu r1,-FR(r1)
 std r14,112(r1)
 std r15,120(r1)
 std r16,128(r1)
 std r17,136(r1)
 std r18,144(r1)
 std r19,152(r1)
 std r20,160(r1)
 std r21,168(r1)
 std r22,176(r1)
 std r23,184(r1)
 std r27,192(r1)
 std r28,200(r1)
 std r29,208(r1)
 std r30,216(r1)
 std r31,224(r1)
 li r14,D1*STEP+464
 li r15,48
 li r16,276
 li r17,359
 li r18,567
 li r19,692
 li r20,723
 li r21,D2*STEP
 mr r22,r26
 li r11,0
 li r30,0
 mr r31,r25
sr_list:                        # r22, r11 = which list, r30 = number of the first object, r31 = the object
 stw r11,232(r1)
 lis r12,0xdd83f0@ha
 addi r12,r12,0xdd83f0@l
 STATE
 cmpw r30,r29
 bge sr_done
 addi r31,r31,-D1*STEP          # first requests
 li r0,D1
 mtctr r0
1:
 AHEAD
 addi r31,r31,STEP
 bdnz 1b
 b sr_loop
 .align 4
sr_loop:
 AHEAD
 lwz r4,464(r31)
 lbz r3,359(r31)
 andi. r0,r4,0x40
 beq sr_next                    # not in use
 lwz r5,0(r31)
 lwz r6,8(r31)
 lwz r7,712(r31)
 lwz r8,320(r31)
 lhz r9,692(r31)
 lbz r10,708(r31)
 lwz r11,564(r31)
 lwz r12,468(r31)
 xor r5,r5,r30                  # its number is its place
 rlwinm r6,r6,0,17,17           # no end of life (0x4000)
 rlwinm r4,r4,0,7,7             # +464: 0x100
 rlwinm r10,r10,0,25,27         # +708: 0x70
 or r7,r7,r8                    # no link, no countdown
 or r9,r9,r10                   # no waiting word (+692)
 or r11,r11,r12                 # no body part list, no client
 or r5,r5,r6
 cmpwi cr1,r3,6
 or r4,r4,r7
 or r9,r9,r11
 or r4,r4,r5
 cmpwi cr5,r3,23
 or r4,r4,r9
 bne cr1,sr_other
 lwz r5,12(r31)                 # kind 6: also no way to go
 lwz r6,720(r31)
 lbz r8,16(r31)
 lbz r9,48(r31)
 lwz r10,484(r31)
 rlwinm r5,r5,0,16,16           # 0x8000
 or r6,r6,r8
 or r9,r9,r10
 or r4,r4,r5
 or r6,r6,r9
 or r4,r4,r6
 b sr_ask
sr_other:
 cmpwi cr6,r3,0
 beq cr5,2f
 cmpwi cr7,r3,19
 beq cr6,2f
 cmpwi cr1,r3,16
 beq cr7,2f
 cmpwi cr5,r3,21
 beq cr1,2f
 bne cr5,sr_old
2:
 or r4,r4,r23
sr_ask:
 lwz r6,528(r31)
 lwz r5,536(r31)
 cmpwi r4,0
 lwz r7,276(r31)
 cmpw cr1,r6,r28
 lwz r8,716(r31)
 bne sr_old
 cmpwi cr5,r5,0
 beq cr1,sr_old                 # had its turn already
 cmpw cr6,r5,r27
 ble cr5,3f
 ble cr6,sr_old                 # time to think
3:
 cntlzw r8,r8
 stw r28,528(r31)
 rlwinm r8,r8,19,7,7            # 0x1000000 when +716 is 0
 xoris r8,r8,0x100
 rlwimi r8,r7,0,0,6             # +276: bit 0 = has a user, +277 and +278 = 0
 cmplw r8,r7
 beq sr_next
 stw r8,276(r31)
sr_next:
 addi r30,r30,1
 addi r31,r31,STEP
 cmpw r30,r29
 blt sr_loop
sr_done:
 lwz r11,232(r1)
 cmpwi r11,0
 addi r22,r26,20
 bne sr_end
 li r11,1024
 li r30,1024
 addis r31,r25,13               # object 1024
 addi r31,r31,0x4000
 b sr_list
sr_old:
 stw r30,5436(r26)
 mr r3,r31
 bl a327d3c
 mr r3,r31
 bl a326e60
 lwz r11,232(r1)
 lis r12,0xdd83f0@ha
 lwz r30,5436(r26)
 addi r12,r12,0xdd83f0@l
 STATE
 b sr_next
sr_end:
 ld r14,112(r1)
 ld r15,120(r1)
 ld r16,128(r1)
 ld r17,136(r1)
 ld r18,144(r1)
 ld r19,152(r1)
 ld r20,160(r1)
 ld r21,168(r1)
 ld r22,176(r1)
 ld r23,184(r1)
 ld r27,192(r1)
 ld r28,200(r1)
 ld r29,208(r1)
 ld r30,216(r1)
 ld r31,224(r1)
 addi r1,r1,FR
 b a3288e0
