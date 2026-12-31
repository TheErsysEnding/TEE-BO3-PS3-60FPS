# Two system functions are asked in every picture although their answers hardly ever change; each call costs the main thread about .25 ms, most of it asleep:
#  - sceNpManagerGetStatus while the console is not signed in (4ace7c)
#  - cellPadGetInfo2, which pads are connected (58c8f4)
# Now the real question is asked every 100 ms at most, in between the last answer is given again. POLLW: work memory, 160 bytes, zero at the start.
#  +0 time of the last status, +4 result, +8 status;  +16 time of the last pad list, +20 result, +24 list (124 bytes)
 .text
 .align 4
 .globl np_status
np_status: std 2,40(1)      # the import stub would have saved the TOC in the frame of the caller, who reloads it from there
 mflr 0
 std 0,16(1)
 stdu 1,-0x90(1)
 std 31,0x80(1)
 std 30,0x78(1)
 mr 31,3
 lis 30,POLLW@ha
 addi 30,30,POLLW@l
 bl poll_due
 bne 7,1f
 mr 3,31
 bl aa3a354                  # the import stub, its library may change r2
 ld 2,40(1)
 stw 3,4(30)
 lwz 4,0(31)
 stw 4,8(30)
1: lwz 4,8(30)
 stw 4,0(31)
 lwa 3,4(30)
 b poll_end
 .globl pad_info
pad_info: std 2,40(1)
 mflr 0
 std 0,16(1)
 stdu 1,-0x90(1)
 std 31,0x80(1)
 std 30,0x78(1)
 mr 31,3
 lis 30,(POLLW+16)@ha
 addi 30,30,(POLLW+16)@l
 bl poll_due
 bne 7,4f
 mr 3,31
 bl aa39c94
 ld 2,40(1)
 stw 3,4(30)
 li 5,31
 mtctr 5
 addi 4,31,-4
 addi 5,30,4
2: lwzu 6,4(4)
 stwu 6,4(5)
 bdnz 2b
 li 5,7                      # port_status[7]: "assignment changed" (2) is reported only once by the real function, so not again from here
 mtctr 5
 addi 5,30,16
3: lwzu 6,4(5)
 rlwinm 6,6,0,31,29
 stw 6,0(5)
 bdnz 3b
 b 6f
4: li 5,31
 mtctr 5
 addi 4,30,4
 addi 5,31,-4
5: lwzu 6,4(4)
 stwu 6,4(5)
 bdnz 5b
6: lwa 3,4(30)
poll_end: ld 31,0x80(1)
 ld 30,0x78(1)
 addi 1,1,0x90
 ld 0,16(1)
 mtlr 0
 blr
# cr7 = eq: more than 100 ms since the time at 0(r30) (or first call), the time is renewed;  ne: use the old answer
poll_due: lwz 4,0(30)
 mftb 5
 clrldi 5,5,32
 cmpwi 0,4,0
 beq 0,7f
 subf 6,4,5
 clrldi 6,6,32
 lis 7,POLLT@h
 ori 7,7,POLLT@l
 cmpld 0,6,7
 bge 0,7f
 crclr 30
 blr
7: ori 5,5,1
 stw 5,0(30)
 crset 30
 blr
