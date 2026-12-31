# Places where the patch takes part (faster figures). Linked behind the code of the game.
 .machine ppc64
 .text
 .globl _start
_start:
# 1f34c0 "bl hook_vp" (was bl 4094f0): a vertex program has been loaded, r4 = its record
 .globl hook_vp
hook_vp: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 std 4,0x70(1)
 bl g_vpfix
 ld 3,0x70(1)
 lis 4,vptpl@h; ori 4,4,vptpl@l
 lis 5,vpknown@h; ori 5,5,vpknown@l
 lis 6,STAT@h; ori 6,6,STAT@l
 lis 7,0x1b7; ori 7,7,0xe508
 lis 8,0x255; ori 8,8,0x2460
 bl .vp_loaded
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
# 40fea8 "bl hook_mem" (was bl 5895f0): command memory of one picture; its end is now the place for the bone commands, filled with "return"
 .globl hook_mem
hook_mem: mflr 0
 std 0,16(1)
 stdu 1,-0x70(1)
 bl g_alloc
 clrldi. 4,3,32
 beq 2f
 addis 4,4,ROOM@ha
 addi 4,4,ROOM@l-4
 lis 0,(FULL-ROOM)/4@h; ori 0,0,(FULL-ROOM)/4@l
 mtctr 0
 lis 0,2
1: stwu 0,4(4)
 bdnz 1b
2: addi 1,1,0x70
 ld 0,16(1)
 mtlr 0
 blr
 .align 4
vpknown:  .long 0xa035e015
 .long 0x0
 .align 4
vptpl:
 .long 0x1a9c6c,0x889f4f0d,0x810000c1,0xe0c1fffc
 .long 0x1c6c,0x340000d,0xea86c083,0x6041fffc
 .long 0x191c6c,0x800e00,0x106c0c3,0x6041fffe
 .long 0x199c6c,0x801e00,0x106c0c3,0x6041fffe
 .long 0x1a1c6c,0x802e00,0x106c0c3,0x6041fffe
 .long 0x191c6d,0x1000e2a,0x8106c0c3,0x7921fffe
 .long 0x199c6d,0x1001e2a,0x8106c0c3,0x79a1fffe
 .long 0x1a1c6d,0x1002e2a,0x8106c0c3,0x7a21fffe
 .long 0x191c6e,0x1000e55,0x106c0c3,0x7921fffe
 .long 0x199c6e,0x1001e55,0x106c0c3,0x79a1fffe
 .long 0x1a1c6e,0x1002e55,0x106c0c3,0x7a21fffe
 .long 0x191c6f,0x1000e7f,0x8106c0c3,0x7921fffe
 .long 0x199c6f,0x1001e7f,0x8106c0c3,0x79a1fffe
 .long 0x1a1c6f,0x1002e7f,0x8106c0c3,0x7a21fffe
 .long 0x1a9c6c,0x485f5000,0x186c085,0xc0403ffc
 .long 0x1a9c6c,0xdf600d,0xea86c080,0x61fffc
 .long 0x1b1c6c,0x5f7000,0x186c083,0x60403ffc
 .long 0x1b1c6c,0x11f8000,0x6a8000c3,0x4061dffc
 .long 0x1b9c6c,0x6400001,0xec86c083,0x6041fffc
 .long 0x1c1c6c,0x640002b,0xec86c083,0x6041fffc
 .long 0x1c9c6c,0x6400055,0xec86c083,0x6041fffc
 .long 0x191c6c,0x800e00,0x106f743,0x6041fffc
 .long 0x199c6c,0x800e00,0x106f843,0x6041fffc
 .long 0x1a1c6c,0x800e00,0x106f943,0x6041fffc
 .long 0x1b1c6c,0x11f802a,0xea8000c3,0x4061dffc
 .long 0x1b9c6c,0x6400001,0xec86c083,0x6041fffc
 .long 0x1c1c6c,0x640002b,0xec86c083,0x6041fffc
 .long 0x1c9c6c,0x6400055,0xec86c083,0x6041fffc
 .long 0x191c6c,0x1000e2a,0x8106f743,0x7921fffc
 .long 0x199c6c,0x1000e2a,0x8106f843,0x79a1fffc
 .long 0x1a1c6c,0x1000e2a,0x8106f943,0x7a21fffc
 .long 0x1b1c6c,0x11f8055,0x6a8000c3,0x4061dffc
 .long 0x1b9c6c,0x6400001,0xec86c083,0x6041fffc
 .long 0x1c1c6c,0x640002b,0xec86c083,0x6041fffc
 .long 0x1c9c6c,0x6400055,0xec86c083,0x6041fffc
 .long 0x191c6c,0x1000e55,0x106f743,0x7921fffc
 .long 0x199c6c,0x1000e55,0x106f843,0x79a1fffc
 .long 0x1a1c6c,0x1000e55,0x106f943,0x7a21fffc
 .long 0x1b1c6c,0x11f807f,0xea8000c3,0x4061dffc
 .long 0x1b9c6c,0x6400001,0xec86c083,0x6041fffc
 .long 0x1c1c6c,0x640002b,0xec86c083,0x6041fffc
 .long 0x1c9c6c,0x6400055,0xec86c083,0x6041fffc
 .long 0x191c6c,0x1000e7f,0x8106f743,0x7921fffc
 .long 0x199c6c,0x1000e7f,0x8106f843,0x79a1fffc
 .long 0x1a1c6c,0x1000e7f,0x8106f943,0x7a21fffc
 .long 0x1a9c6c,0x5f5000,0x186c083,0x60403ffc

 .align 4
# Routines for the main thread proposals (BO3 zombies 1.07). Linked at 0xdcfc00, data at 0x2c9e800..0x2c9ec60 (zeroed bss tail, behind the measuring records of all builds, below the queue 0x2c9f000).
# SW word 0x2c9e810: a set bit switches a routine OFF (original code runs): 1=P1 2=P2 4=P4 8=P5 16=P6 32=P3
 .set DH,0x2c9
 .set ST,3712             # P3: 0 armed, 1 entity set-up suspended, 2 resumed, 3 off
 .set RES,3716            # P3: result of e48d0
 .set CL,3720             # P3: local client (8 bytes)
 .set SW,3728
 .set FILL,3732           # P2: 0 idle, 1 armed, 2 layout done, 3 layout and render done
 .set BM,3744             # P3: jump buffer main  (0x220)
 .set BE,4288             # P3: jump buffer entity set-up (0x220)
 .macro off bit              # cr0 = ne when the routine is switched off; uses r0, r12
 lis 12,DH
 lwz 12,SW(12)
 andi. 0,12,\bit
 .endm
# --- P1a: 154938 "b p1a": empty sound slot -> return at once
p1a: off 1
 bne 1f
 lwz 0,0(5)
 cmpwi 0,0
 beqlr
1: stdu 1,-0xb0(1)
 b a15493c
# --- P1b: 9c030 "b p1b": none of the 10 records has the wanted id -> skip copy and loop
p1b: off 1
 bne 2f
 lis 7,0x194
 lhz 7,0x7874(7)
 li 0,10
 mtctr 0
 addi 4,31,0x464
1: lhzu 0,16(4)
 cmpw 0,7
 beq 2f
 bdnz 1b
 b a9c0a8
2: lwz 3,0x250(31)
 b a9c034
# --- P1c: e4644 "bl p1c" (was bl e2e50): prefetch the client entity after the next one
p1c: off 1
 bne 1f
 addi 11,25,2
 cmpw 11,28
 bge 1f
 lwz 11,4(31)
 addi 12,26,8
 lwzx 12,11,12
 mulli 12,12,1592
 lwzx 11,29,30
 add 12,12,11
 addis 12,12,0x19
 addi 12,12,-0x2000
 clrldi 12,12,32
 li 11,0x250
 dcbt 12,11
 li 11,0x390
 dcbt 12,11
 li 11,0x474
 dcbt 12,11
 li 11,0x4f4
 dcbt 12,11
 li 11,0x5f4
 dcbt 12,11
1: b ae2e50
# --- P4: e5d20 "b p4": object without animation tree -> nothing to advance
p4: off 4
 bne 1f
 lwz 0,0(4)
 cmpwi 0,0
 beqlr
1: stdu 1,-0xa0(1)
 b ae5d24
# --- P5: 1917c and 19338 "bl p5": wake only when the helper sleeps (the async worker always does)
p5: off 8
 bne 1f
 lis 12,0xe4
 lwz 12,0x6710(12)
 cmpwi 12,2
 bge 1f
 std 2,40(1)                 # the skipped import stub would have saved the TOC here, the caller reloads it
 blr
1: b aa3be54
# --- P6: 5f9988 "bl p6": sound job straight to the helper's own queue
p6: off 16
 beq 1f
 b a61e378
1: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 std 3,0x70(1)
 std 4,0x78(1)
 li 3,2
 bl a1719c
 mr 5,3
 ld 3,0x70(1)
 ld 4,0x78(1)
 li 6,0
 bl a61e210
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
# --- P2: 16f42c "bl arm" (was bl d1e70)
arm: off 2
 li 11,0
 bne 1f
 lis 12,0xf8                 # menu jobs switched on by dvar f84510? then nothing to do here
 lwz 12,0x4510(12)
 lbz 12,8(12)
 cmpwi 12,0
 bne 1f
 li 11,1
1: lis 12,DH
 stw 11,FILL(12)
 b ad1e70
# --- P2: 41e880, 41e8cc, 41e8dc "bl fill" (was bl 61e640, r3 = job type to wait for)
fill: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 std 3,0x70(1)
 lis 11,DH
 lwz 12,FILL(11)
 cmpwi 12,1
 beq 1f
 cmpwi 12,2
 bne 3f
 lis 10,0xe0                 # render only after Draw2D is through (same test as the wait at 1e3e48)
 lwz 10,-0x1080(10)
 ld 10,0x18(10)
 cmpdi 10,0
 bne 3f
 lwsync
 li 12,3
 stw 12,FILL(11)
 lbz 3,0(14)
 extsb 3,3
 bl a53d948
 b 3f
1: li 12,2
 stw 12,FILL(11)
 lbz 3,0(14)
 extsb 3,3
 bl a53e8f8
 lbz 3,0(14)
 extsb 3,3
 bl a53deb4
3: ld 3,0x70(1)
 bl a61e640
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
# --- P2: 1e3e04 "bl s1", 1e3e28 "bl s2", 1e3e94 "bl s3": skip what is already done
s1: lis 12,DH
 lwz 12,FILL(12)
 cmpwi 12,2
 bgelr
 b a53e8f8
s2: lis 12,DH
 lwz 12,FILL(12)
 cmpwi 12,2
 bgelr
 b a53deb4
s3: lis 11,DH
 lwz 12,FILL(11)
 li 0,0
 stw 0,FILL(11)
 cmpwi 12,3
 beqlr
 b a53d948
# --- P3: 16e7d0 "b c1" (was bl e48d0)
c1: off 32
 li 11,0
 beq 1f
 li 11,3
1: lis 12,DH
 stw 11,ST(12)
 beq 2f
 bl ae48d0
 b a16e7d4
2: std 3,CL(12)
 addi 3,12,BM
 bl a953304                  # setjmp(main)
 cmpwi 3,0
 bne 4f
 lis 12,DH
 ld 3,CL(12)
 lis 0,-2                    # entity set-up runs 96 KB further down (worst static depth in between: 67 KB)
 ori 0,0,0x8000
 stdux 1,1,0
 bl ae48d0
 ld 1,0(1)
 lis 12,DH
 lwz 0,ST(12)
 cmpwi 0,0
 bne 3f
 b a16e7d4                   # returned early, never suspended: r3 is the result
3: li 0,0
 stw 0,ST(12)
 addi 3,12,BM
 li 4,1
 bl a953428                  # back into c3
4: lis 12,DH
 lwa 3,RES(12)
 b a16e7d4
# --- P3: e5970 "b c2" (was bl 61e640)
c2: lis 12,DH
 lwz 0,ST(12)
 cmpwi 0,0
 bne 1f
 lwz 0,0x70(1)
 stw 0,RES(12)
 li 0,1
 stw 0,ST(12)
 addi 3,12,BE
 bl a953304                  # setjmp(entity set-up)
 cmpwi 3,0
 bne 1f
 lis 12,DH
 addi 3,12,BM
 li 4,1
 bl a953428                  # main goes on with the prediction
1: ld 3,0x60f8(1)
 bl a61e640
 b ae5974
# --- P3: 16eaf4 "b c3" (was bl 1197c8)
c3: bl a1197c8
 lis 12,DH
 lwz 0,ST(12)
 cmpwi 0,1
 bne 1f
 li 0,2
 stw 0,ST(12)
 addi 3,12,BM
 bl a953304
 cmpwi 3,0
 bne 1f
 lis 12,DH
 addi 3,12,BE
 li 4,1
 bl a953428                  # finish the entity set-up now
1: b a16eaf8

 .align 4
 .globl h_pmove
h_pmove:                       # instead of the call of the movement, r3 = its record, first word = player state
 mflr 0; std 0,16(1); stdu 1,-128(1); std 3,112(1)
 bl a73cdb8
 ld 3,112(1); clrldi 3,3,32; lwz 3,0(3)
 bl .pred_after
 addi 1,1,128; ld 0,16(1); mtlr 0; blr
 .align 4
 .globl h_snap
h_snap:                        # instead of 'li r3,744' in front of the copy: r24 client data, r18 server's state, r19 predicted state
 mflr 0; std 0,16(1); stdu 1,-128(1)
 ori 3,24,0; ori 4,18,0; ori 5,19,0
 bl .pred_snap
 addi 1,1,128; ld 0,16(1); cmpwi 3,0; mtlr 0; bne 1f
 li 3,744; blr
1: b a118e8c
