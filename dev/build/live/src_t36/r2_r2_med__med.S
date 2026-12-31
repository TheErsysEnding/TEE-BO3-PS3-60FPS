# med: frame times of the last 32 (processor) and 20 (chip) pictures: average, spread, middle, smallest, largest. The middle value came from a full sort with a compare function (25 us each, twice per picture)
 .text
 .align 4
# ---- 10bf44 and 10bf88 "bl med" (were bl 10bc98): r3 = history (+0 32 values, +128 how many count, +132 running number, +136 last, +140 sum, +144 average, +148 spread, +152 middle = number 16
#      of the sorted list, +156 smallest, +160 largest), f1 = new value. Same arithmetic in the same order. Old way: while the history is not full yet and for values that are not ordinary positive numbers
 .globl med
med: lwz 4,128(3)
 lwz 5,132(3)
 addi 6,4,-17
 addi 7,4,-1
 cmplwi 6,15                 # 17 to 32 values
 cmpw 1,5,7                  # all of them there
 bgt 9f
 blt 1,9f
 rlwinm 9,5,2,25,29          # place of the new value
 lis 11,mdc@ha
 addi 12,1,-0x100
 addi 11,11,mdc@l
 stfsx 1,3,9
 clrrdi 12,12,4              # 128 bytes, 16 byte border, below the stack pointer (no calls from here)
 lvx 19,0,11                 # largest finite number, four times
 li 6,0x50
 li 7,0x60
 li 8,0x70
 stvx 19,12,6                # places 20..31 stay so if there are only 20 values
 stvx 19,12,7
 stvx 19,12,8
 li 6,0x40
 stvx 19,12,6
 mtctr 4
 addi 10,12,-4
 lfs 4,0(11)                 # smallest so far
 lfs 3,16(11)                # largest so far: 0
 lfs 0,20(11)                # 1.0
 fmr 2,3                     # average
 fmr 5,3                     # sum
 fmr 8,3                     # number of the value
 fmr 10,3                    # spread
1: lfsx 9,3,9
 addi 9,9,-4
 fadds 8,8,0
 rlwinm 9,9,0,25,29
 fsubs 6,9,2
 fadds 5,5,9
 stfsu 9,4(10)
 fsub 11,9,4
 fsub 12,3,9
 fdivs 7,6,8
 fsel 4,11,4,9
 fsel 3,12,3,9
 fadds 2,2,7
 fsubs 7,9,2
 fmadds 10,6,7,10
 bdnz 1b
# the middle one = the largest value with at most 16 smaller ones
 li 5,0x10
 li 6,0x20
 li 7,0x30
 li 8,0x40
 lvx 0,0,12
 lvx 1,12,5
 lvx 2,12,6
 lvx 3,12,7
 li 9,0x50
 li 10,0x60
 li 11,0x70
 lvx 4,12,8
 lvx 5,12,9
 lvx 6,12,10
 lvx 7,12,11
 vmaxuw 8,0,1
 vmaxuw 9,2,3
 vmaxuw 10,4,5
 vmaxuw 11,6,7
 vmaxuw 8,8,9
 vmaxuw 10,10,11
 vmaxuw 8,8,10
 vcmpgtuw. 8,8,19            # negative, infinite or not a number: old way (it writes everything again)
 bne 6,9f
 li 0,8
 mtctr 0
 mr 10,12
 vspltisw 19,0
2: lvx 8,0,10
 addi 10,10,16
 vspltisw 12,-1
 vspltisw 13,0
 vspltisw 14,0
 vspltisw 15,0
 vsldoi 9,8,8,4
 vsldoi 10,8,8,8
 vsldoi 11,8,8,12
 .irp T,0,1,2,3,4,5,6,7
 vcmpgtuw 16,8,\T
 vcmpgtuw 17,9,\T
 vcmpgtuw 18,10,\T
 vsubuwm 12,12,16
 vcmpgtuw 16,11,\T
 vsubuwm 13,13,17
 vsubuwm 14,14,18
 vsubuwm 15,15,16
 .endr
 vsldoi 13,13,13,12
 vsldoi 14,14,14,8
 vsldoi 15,15,15,4
 vadduwm 12,12,13
 vadduwm 14,14,15
 vspltisw 16,15
 vadduwm 12,12,14            # how many are smaller, minus 1
 vcmpgtsw 12,12,16
 vandc 8,8,12
 vmaxuw 19,19,8
 bdnz 2b
 vsldoi 8,19,19,8
 li 6,152
 vmaxuw 19,19,8
 lwz 5,132(3)
 vsldoi 8,19,19,4
 fdivs 9,5,8                 # sum / number
 fsubs 11,8,0                # number - 1
 vmaxuw 19,19,8
 addi 5,5,1
 stfs 1,136(3)
 stfs 5,140(3)
 stfs 9,144(3)
 fdivs 10,10,11
 stfs 4,156(3)
 stfs 3,160(3)
 stvewx 19,3,6
 stw 5,132(3)
 stfs 10,148(3)
 blr
9: b a10bc98
 .align 4
mdc: .long 0x7f7fffff,0x7f7fffff,0x7f7fffff,0x7f7fffff
 .long 0,0x3f800000,0,0
