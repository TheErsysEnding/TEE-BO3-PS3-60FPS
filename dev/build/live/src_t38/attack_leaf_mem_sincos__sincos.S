# float _FSin(float x, int q) (9073e4): q = 0 sinf, 1 cosf; 340 places call it, all with 0 or 1.
# The old function tests x with 906f5c (store, read back as 16 bits), rounds with a branch, moves the number of quarter turns over the stack to an integer
# register and back and takes two or three branches that depend on compares.  Here the usual case (|x| < 40) is straight code: both polynomials are
# calculated, quarter and sign are taken from the fractions of (n+q)/4 and (n+q)/2 in floating point.  Everything else goes to the old code.
# Same operations in single precision, same order, so the same result bit for bit.
 .text
 .align 6
fs_k: .float 16.0, 16.25        # [q] bias of (n+q)/4
fs_ph: .float 0.5
fs_mh: .float -0.5
fs_1: .float 1.0
fs_q: .float 0.25
fs_lim: .float 40.0             # the old code reduces x from 40.7 on
fs_2p: .long 0x3f22f983         # 2/pi
fs_c1: .long 0xbfc90fda         # -pi/2 in two parts
fs_c2: .long 0xb3a22169
fs_ca: .long 0xbab24993         # cosine
fs_cb: .long 0x3d2aa036
fs_cc: .long 0x3effffdf
fs_sa: .long 0xb94c8c6e         # sine
fs_sb: .long 0x3c088342
fs_sc: .long 0x3e2aaaa1
 .globl fs_new
fs_new:
#<
 lis 9,fs_k@ha
 addi 9,9,fs_k@l
 slwi 10,4,2
 fabs 5,1
 lfs 2,fs_ph-fs_k(9)
 lfs 0,fs_2p-fs_k(9)
 lfs 4,fs_mh-fs_k(9)
 fmuls 3,1,0                    # x * 2/pi
 lfs 6,fs_lim-fs_k(9)
 fsel 4,1,2,4                   # +-0.5 with the sign of x
 lfs 8,fs_q-fs_k(9)
 fcmpu 1,5,6
 lfsx 9,10,9                    # 16 + q/4
 fadds 3,3,4
 fctidz 3,3
 lfs 7,fs_c1-fs_k(9)
 fcfid 3,3                      # n = number of quarter turns
 fadd 11,9,9                    # 32 + q/2
 fsub 10,9,2                    # 15.5 + q/4
 lfs 12,fs_c2-fs_k(9)
 fmadd 9,3,8,9                  # (n+q)/4 + 16
 fmadd 11,3,2,11                # (n+q)/2 + 32
 fmadds 5,3,7,1                 # x - n * pi/2, first part
 lfs 7,fs_cb-fs_k(9)
 fsub 2,2,2                     # +0
 lfs 13,fs_1-fs_k(9)
 lfs 0,fs_sa-fs_k(9)
 fmadd 10,3,8,10                # (n+q)/4 + 15.5
 fctidz 4,9
 lfs 6,fs_ca-fs_k(9)
 fctidz 8,11
 bnl- 1,fs_old                  # live: f1 r4 (arguments of the old function; large, infinite or NaN)
 fmadds 1,3,12,5                # r = rest of the angle
 fcfid 4,4
 fcfid 8,8
 lfs 9,fs_sb-fs_k(9)
 fmuls 3,1,1                    # z = r * r
 lfs 12,fs_sc-fs_k(9)
 fneg 5,13                      # -1
 fsub 10,10,4                   # >= 0 when bit 1 of n+q is set (result negative)
 fsub 11,8,11                   # 0 when n+q is even (sine), otherwise -0.5 (cosine)
 fmadds 2,1,3,2                 # r * z (+0 keeps the sign of the result for x = -0)
 fmadds 0,3,0,9                 # sine:   z * a + b
 fmadds 6,3,6,7                 # cosine: z * a + b
 lfs 4,fs_cc-fs_k(9)
 fsel 10,10,5,13                # sign: -1 or 1
 fsel 1,11,1,13                 # sine r, cosine 1
 fsel 2,11,2,3                  # sine r*z, cosine z
 fmsubs 0,3,0,12
 fmsubs 6,3,6,4
 fmuls 1,1,10
 fmuls 2,2,10
 fsel 0,11,0,6
 fmadds 1,2,0,1
#>
 blr
 .align 3
 .globl fs_old
fs_old: stdu 1,-160(1)          # first word of the old function, then on in it
 b a9073e8
