# 96bc78(simplex, mask, result): point of the simplex (1 point, line, triangle) next to the origin, part of the collision test (GJK), 1500 calls per server frame.
# The old function copies the points chosen by the mask with a loop to its stack and loads them from there, that is half of its time.  Here the places come out
# of a table.  The calculation is the same, step by step; the branch for flat triangles stands at the end, where its condition is known already.
# Flat triangles (area too small) and an empty mask: old function from its beginning (nothing is written before).
# Only registers that the old function changes as well: r3, r4, r6-r12, v2-v13, cr0, cr6.
 .text
 .align 6
sx_t:                           # for every mask: offsets of the first, second, third point, number (at most 3)
 .byte 160,160,160,0,  160,160,160,1,  176,160,160,1,  160,176,160,2
 .byte 192,160,160,1,  160,192,160,2,  176,192,160,2,  160,176,192,3
 .byte 208,160,160,1,  160,208,160,2,  176,208,160,2,  160,176,208,3
 .byte 192,208,160,2,  160,192,208,3,  176,192,208,3,  160,176,192,3
 .globl sx_new
sx_new:
 lis 7,sx_t@ha
 clrldi 3,3,32                  # like the old function: only the lower half of the address counts
 rlwinm 6,4,2,26,29
 addi 7,7,sx_t@l
 lis 8,0x97
 lwzx 6,7,6
 addi 8,8,-17328                # constants of the old function: 2.0, order y z x w, smallest area
 rlwinm 9,6,8,24,31
 rlwinm 10,6,16,24,31
 rlwinm 11,6,24,24,31
 clrlwi 6,6,30
 lvx 8,9,3                      # A
 cmpwi 0,6,2
 lvx 4,10,3                     # B
 vspltisw 13,-1
 lvx 3,11,3                     # C
 li 9,16
 lvx 2,0,8
 blt- 0,sx_1
 vsubfp 7,4,8                   # B - A
 vspltisw 6,0
 vslw 13,13,13                  # -0
 vspltw 2,2,0                   # 2.0
 bne+ 0,sx_3
 vmaddfp 3,7,7,6
 vmaddfp 9,8,7,6
 vspltw 5,3,0
 vspltw 4,3,1
 vspltw 3,3,2
 vspltw 10,9,0
 vspltw 11,9,1
 vaddfp 5,5,4
 vspltw 9,9,2
 vaddfp 10,10,11
 vaddfp 3,5,3                   # square of the length
 vrefp 12,3
 vaddfp 9,10,9                  # A * (B - A)
 vnmsubfp 11,12,3,2
 vmaddfp 4,12,11,13
 vnmsubfp 12,4,3,2
 vmaddfp 4,4,12,13
 vnmsubfp 2,4,3,2
 vmaddfp 2,4,2,13
 vmaddfp 2,2,9,13
 vmaddfp 2,7,2,6
 vsubfp 2,8,2
 stvx 2,0,5
 blr
sx_3:
 lvx 10,9,8
 vsubfp 5,3,8                   # C - A
 li 11,32
 vperm 9,7,7,10
 lvx 12,11,8
 vperm 11,5,5,10
 vmaddfp 9,9,5,6
 vmaddfp 11,7,11,6
 vsubfp 9,11,9
 vperm 10,9,9,10                # normal N
 vspltw 12,12,0
 vmaddfp 9,10,10,6
 vmaddfp 5,8,10,6
 vspltw 4,9,0
 vspltw 11,9,1
 vspltw 9,9,2
 vspltw 7,5,0
 vaddfp 4,4,11
 vspltw 11,5,1
 vspltw 5,5,2
 vaddfp 9,4,9                   # N * N
 vaddfp 7,7,11
 vcmpgtfp. 12,9,12
 vrefp 3,9
 vaddfp 5,7,5                   # A * N
 vnmsubfp 8,3,9,2
 vmaddfp 3,3,8,13
 vnmsubfp 11,3,9,2
 vmaddfp 3,3,11,13
 vnmsubfp 2,3,9,2
 vmaddfp 2,3,2,13
 vmaddfp 2,2,5,13
 vmaddfp 2,10,2,6
 beq- 6,sx_old
 stvx 2,0,5
 blr
sx_1: cmpwi 0,6,0
 beq- 0,sx_old
 stvx 8,0,5
 blr
 .globl sx_old
sx_old: stdu 1,-176(1)
 b a96bc7c
