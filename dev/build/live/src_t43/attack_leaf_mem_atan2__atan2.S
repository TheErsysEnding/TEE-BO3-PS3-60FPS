# float atan2f(float y, float x) (9054a0).  The old function sends both numbers over the stack to integer registers and back (four loads that wait for their
# store) and takes about ten branches, five of them after compares of floating point numbers.  Here: signs, size and the table are chosen with fsel while the
# division runs; the only question behind the division ("is the ratio above tan 15 degrees") is answered before it with an exact product (fused, double).
# The two or three divisions and all operations in single precision are the old ones, so the result is the same bit for bit.
# Infinite, NaN and numbers above 1e38 go to the old code.
 .text
 .align 6
at_k: .double 0.26794920861721039  # border of "ratio > 0.2679492": middle between that number and the next one, 0x3e8930a3 + half a step
at_0: .float 0.0
at_1: .float 1.0
at_big: .float 1.0e38
at_e: .long 0x33800000          # 2^-24
at_ca: .long 0x3f03d56a         # polynomials
at_cb: .long 0x3da9942b
at_cc: .long 0x3f592ab8
at_r3: .long 0x3fddb3d7         # square root of 3
at_pi: .long 0x40490fdb         # pi
at_p2: .long 0x3fc90fdb         # pi/2
at_p6: .long 0x3f060a92         # pi/6
at_p3: .long 0x3f860a92         # pi/3
at_2p3: .long 0x40060a92        # 2/3 pi
at_5p6: .long 0x40278d36        # 5/6 pi
 .globl at_new
at_new:
#<
 fabs 0,1                       # |y|
 lis 9,at_k@ha
 fabs 3,2                       # |x|
 addi 9,9,at_k@l
 fsub 9,3,0                     # |x| - |y|
 fadd 10,3,0
 lfd 13,0(9)
 lfs 6,at_big-at_k(9)
 lfs 7,at_1-at_k(9)
 fnmsub 12,13,0,3               # |x| - border * |y|
 fneg 8,7
 fnmsub 11,13,3,0               # |y| - border * |x|  (exact sign)
 fsel 5,9,0,3                   # the smaller one
 fcmpu 1,10,6
 lfs 4,at_0-at_k(9)
 fsel 3,9,3,0                   # the larger one
 fcmpu 7,1,4
 fcmpu 5,11,4
 fcmpu 6,12,4
 fsel 13,1,7,8                  # sign of y: 1 or -1
 fsel 10,2,7,8                  # sign of x
 fdivs 0,5,3
 lfs 11,at_pi-at_k(9)
 fsel 5,9,7,8                   # -1 when |x| < |y|
 bnl- 1,at_old                  # live: f1 f2 (arguments of the old function)
 fmuls 8,10,13
 lfs 6,at_e-at_k(9)
 beq 7,at_y0                    # live: f1 f2 f11
 fsel 11,2,4,11
 crand 25,21,25
 fmuls 8,8,5                    # sign of the arc
 bgt 6,at_r                     # live: r9 f0 f2 f4 f6 f7 f8 f9 f13
 lfs 12,at_p2-at_k(9)
 fsel 2,9,11,12                 # x > 0: 0   |x| < |y|: pi/2   x < 0: pi
#>
at_p:
#<
 fnmsub 5,0,0,6                 # 2^-24 - q*q >= 0: very small, the result is q itself
 fmuls 3,0,0
 lfs 12,at_cb-at_k(9)
 lfs 11,at_ca-at_k(9)
 lfs 10,at_cc-at_k(9)
 fsel 5,5,4,11
 fmadds 10,3,12,10
 fmuls 9,0,3
 fmadds 3,3,10,7
 fmadds 0,9,5,0
 fmuls 2,2,13
 fdivs 0,0,3
 fmadds 1,0,8,2
#>
 blr
at_r:                           # ratio above tan 15 degrees: turn by 30 degrees
#<
 lfs 12,at_r3-at_k(9)
 lfs 11,at_5p6-at_k(9)
 fadds 5,0,12
 lfs 1,at_p6-at_k(9)
 fmsubs 3,0,12,7
 lfs 10,at_p3-at_k(9)
 fsel 1,2,1,11
 lfs 11,at_2p3-at_k(9)
 fsel 10,2,10,11
 fdivs 0,3,5
 fsel 2,9,1,10
#>
 b at_p
at_y0:                          # y = +-0: +-0 for x > 0, +-pi for x < 0, 0 has a sign: 1/0 = +-infinite
#<
 fres 5,1
 fneg 12,11
 fres 6,2                       # sign of x = +-0
 fsel 5,5,11,12
 fsel 6,2,6,2
 fsel 1,6,1,5
#>
 blr
 .globl at_old
at_old: stdu 1,-160(1)          # first word of the old function, then on in it
 b a9054a4
