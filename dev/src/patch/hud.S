# The display (points, ammunition, messages) is a tree of some 600 elements which the main thread walks through twice per picture: 795c64 arranges them, 796e40 draws them.
# 52 percent of the 460 elements the second walk visits are fully transparent. The results stay the same, only the way there is shorter:
#  - every whole number the compiler turned into a floating point number went through the memory, and the processor waits for each of them until the store is through.
#    Turning, tilting and scaling an element is five such numbers, asked twice (796580 before, 796c68 after it), and for 4 of 5 elements all are zero: one test instead
#  - opacity and visibility are tested as whole numbers first; full white (most elements) needs no conversion at all; the others wait once, not four times
#  - the walks take the same way in every picture: the element some places ahead in the way of the last picture is fetched into the cache early
#  - matrices are multiplied and copied with vectors (same order of operations, same rounding)
# HUDW: work memory, zero at the start, 2 x (16 + 4 * 640 + 32) bytes: +0 position in the list, +16 list of the elements in the order of the last walk
 .text
 .align 4
 .set HN,2560
 .set HUDL,HUDW+HN+48
 .globl hud_push
hud_push: lwz 5,52(3)          # 796580: r3 = element, r4 = Lua state
 lwz 6,56(3)
 lhz 7,60(3)
 or 5,5,6
 or. 5,5,7
 beqlr
 stdu 1,-384(1)
 b a796584
 .globl hud_pop
hud_pop: lwz 5,52(3)           # 796c68
 lwz 6,56(3)
 lhz 7,60(3)
 or 5,5,6
 or. 5,5,7
 beqlr
 stdu 1,-128(1)
 b a796c6c
 .align 4
hud_k: .long 0x46fffe00,0,0,0  # 32767.0, an element's 1.0
# 796f58, start of the loop over the brothers: r27 = element, f14..f17 = factors of the parent for a, r, g, b, f21 = smallest visible opacity; result f31, f30, f29, f28
 .globl hud_draw
hud_draw: lis 11,HUDW@ha
 addi 11,11,HUDW@l
 lwz 12,0(11)
 lwz 10,16(11)
1: cmplw 27,10                 # the first one of the list again: from the start
 lwz 3,176(27)                 # next brother
 lhz 6,34(27)                  # opacity
 bne 2f
 li 12,0
2: add 9,11,12
 cmpwi 6,6,0
 lwz 8,16+4*AHEAD(9)
 stw 27,16(9)
 addi 12,12,4
 lwz 5,12(27)                  # lower half of the flags, bit 0 = visible
 cmplwi 7,12,HN
 addi 7,8,8
 addi 8,8,176
 dcbt 0,7
 dcbt 0,8
 bge 7,7f
3: beq 6,8f
 andi. 5,5,1
 beq 8f
 lwz 4,28(27)
 lwz 5,32(27)
 lis 7,0x7fff
 lis 8,hud_k@ha
 ori 7,7,0x7fff
 stw 12,0(11)
 xor 4,4,7
 xor 5,5,7
 lfs 0,hud_k@l(8)
 or. 4,4,5
 bne 5f
 fmuls 28,0,14
 fmuls 31,0,17
 fmuls 30,0,16
 fmuls 29,0,15
4: fcmpu 0,28,21
 blt 9f
 beq 9f
 b a797018
5: lhz 4,28(27)                # some other colour
 lhz 5,30(27)
 lhz 7,32(27)
 extsh 4,4
 extsh 5,5
 extsh 7,7
 extsh 6,6
 std 6,48(1)
 std 4,56(1)
 std 5,64(1)
 std 7,72(1)
 lfd 28,48(1)
 lfd 31,56(1)
 lfd 30,64(1)
 lfd 29,72(1)
 fcfid 28,28
 fcfid 31,31
 fcfid 30,30
 fcfid 29,29
 frsp 28,28
 frsp 31,31
 frsp 30,30
 frsp 29,29
 fmuls 28,28,14
 fmuls 31,31,17
 fmuls 30,30,16
 fmuls 29,29,15
 b 4b
7: li 12,0
 b 3b
8: mr. 27,3
 bne 1b
 stw 12,0(11)
 b a7978b8
9: mr. 27,3
 bne hud_draw
 b a7978b8
# 795ca8, loop over the brothers of the first walk: r27 = element; the original's own fetching of the next brother is left out
 .globl hud_lay
hud_lay: lis 11,HUDL@ha
 addi 11,11,HUDL@l
 lwz 12,0(11)
 lwz 10,16(11)
 cmplw 27,10
 bne 1f
 li 12,0
1: add 9,11,12
 lwz 8,16+4*AHEAD(9)
 stw 27,16(9)
 addi 12,12,4
 cmplwi 7,12,HN
 addi 7,8,8
 addi 9,8,176
 dcbt 0,7
 addi 8,8,204
 dcbt 0,9
 dcbt 0,8
 blt 7,2f
 li 12,0
2: stw 12,0(11)
 b a795cc4
# 7c2c30: r5 = r3 * r4, 4 x 4 numbers
 .globl mat_mul
mat_mul: or 6,3,4
 or 6,6,5
 andi. 6,6,15
 beq 1f
 stdu 1,-176(1)
 b a7c2c34
1: li 6,16
 li 7,32
 li 8,48
 lvx 1,0,3
 vspltisw 0,-1
 lvx 5,0,4
 lvx 16,6,4
 vslw 0,0,0                    # -0.0
 lvx 17,7,4
 lvx 18,8,4
 lvx 2,6,3
 lvx 3,7,3
 lvx 4,8,3
 .macro prod s
 vspltw 10,\s,1
 vspltw 9,\s,0
 vspltw 11,\s,2
 vspltw 12,\s,3
 vmaddfp 13,10,16,0
 vmaddfp 13,9,5,13
 vmaddfp 13,11,17,13
 vmaddfp 13,12,18,13
 .endm
 prod 1
 vor 14,13,13
 prod 2
 vor 15,13,13
 prod 3
 vor 19,13,13
 prod 4
 stvx 14,0,5
 stvx 15,6,5
 stvx 19,7,5
 stvx 13,8,5
 blr
# 7c2988: r4 = r3
 .globl mat_copy
mat_copy: or 6,3,4
 andi. 6,6,15
 beq 1f
 li 7,0
 b a7c298c
1: li 6,16
 li 7,32
 li 8,48
 lvx 1,0,3
 lvx 2,6,3
 lvx 3,7,3
 lvx 4,8,3
 stvx 1,0,4
 stvx 2,6,4
 stvx 3,7,4
 stvx 4,8,4
 blr
