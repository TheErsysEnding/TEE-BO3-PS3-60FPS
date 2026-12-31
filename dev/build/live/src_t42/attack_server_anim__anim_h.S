# anim_h.S - entries of the quicker calculation of figures (decoder: anim.c) and its constants.
# ANIMW = address of a switch word in memory (0 there = everything like the original); --defsym ANIMW=0 = no switch word, always on
# 63db88: "bl 63c0c0" becomes "bl an_dec". There the clip has less than 256 pictures and less than 256 bones (r9 = r10 = 1).
# r3 clip, r4 bones of the figure (halfwords), r7 result (32 bytes per bone), r8 bones to leave out (192 bits), f1 time 0..1, f2 weight
# Goes on in the original for everything unusual, before anything is changed: switch off, more than 144 bones, extra list of bones (bit 0x40), a time that
# is not 0 or 2^-60..1, the note that forbids mixing (word at 1947484), somebody wants bone 191 (= bones that the figure does not have)
 .text
 .globl an_dec
an_dec:
 .if ANIMW
 lis 11,ANIMW@ha; lwz 11,ANIMW@l(11); cmpwi 11,0; beq- 9f
 .endif
 lwz 12,4(3); lbz 0,41(12); lhz 12,44(3)
 rlwinm 0,0,0,25,25; cmpwi 1,0,0; cmplwi 6,12,144; bne- 1,9f; bgt- 6,9f
 lwz 11,20(8); lbz 0,46(3); rlwinm 11,11,0,31,31; cmpwi 11,0; cmpwi 1,0,0; beq- 9f
 lis 5,an_k@ha; addi 5,5,an_k@l; addi 6,13,-27965; clrrdi 6,6,4
 lfs 0,an_one-an_k(5); lfs 13,an_one-an_k+4(5)
 beq- 1,2f; lis 11,0x194; lwz 12,80(3); lhz 11,0x7484(11); mtctr 0
1: lhz 0,8(12); addi 12,12,12; cmpw 0,11; beq- 9f; bdnz 1b
2: fcmpu 0,1,0; bge- 9f; fcmpu 0,1,13; bge+ 3f; fsubs 0,0,0; fcmpu 0,1,0; bne- 9f
3: b an_c
9: b a63c0c0
 .align 4
an_k:                          # layout: kt in anim.c
 .long 0x80402010,0x08040201,0x80402010,0x08040201
 .long 0x00000000,0x00000000,0x01010101,0x01010101
 .long 0x00010001,0x00010001,0x00010001,0x00010001
 .long 0x00010203,0x04050607,0x08090a0b,0x0c0d0e0f
 .long 0,0,0,15
 .long 0x3b808081,0x3b004020,0x38800200,0x39000400        # steps of the packed numbers: 16448.25, 8208.03, 256.0156, 512.0625, all * 2^-22
 .long 0x00000010,0x00000012,0x00000014,0x00000016
 .long 0x00000011,0x00000013,0x00000015,0x00000017
 .long 0x02031011,0x06071415,0x0a0b1819,0x0e0f1c1d
 .long 0x00000010,0x00000011,0x00000012,0, 0x00000013,0x00000014,0x00000015,0
 .long 0x00001011,0x00001213,0x00001415,0, 0x00001617,0x00001819,0x00001a1b,0
 .long 0x00010203,0x08090a0b,0x10111213,0x18191a1b        # table places of four notes
 .long 0x04050607,0x0c0d0e0f,0x14151617,0x1c1d1e1f        # the rest of four notes
 .long 0x1fe0,0x1fe0,0x1fe0,0x1fe0
 .long 0x00020004,0x00060002,0x00040006,0x00030006        # bytes per key of the eight lists
 .long 0x0000ffff,-1,-1,-1                                # table of what never changes: times 0 (one note: n = 0), 255 ..
an_one: .long 0x3f800000,0x21800000                       # 1, 2^-60
 .align 4
