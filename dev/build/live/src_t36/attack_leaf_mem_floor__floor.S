# float floorf(float x) (90592c, 751 places call it).  The old function writes x to the stack, reads it back as four pieces of 16 bits (the load waits for the
# store), cuts the fraction off with tables and compares with 0 in floating point.  Here everything stays in floating point registers, no branch.
# T = x without its fraction; x < T: T - 1; +-0, NaN and numbers from 1e15 on (they have no fraction): x itself.  Same result bit for bit.
 .text
 .align 6
 .globl fl_new
fl_new:
 lis 9,fl_k@ha
 fctidz 0,1
 lfs 2,fl_k@l(9)                # 1.0
 fnabs 3,1                      # -|x|
 lfs 4,fl_k+4@l(9)              # 1e15
 fcfid 0,0                      # T
 fadd 4,3,4                     # 1e15 - |x|
 fsub 5,1,0                     # x - T
 fsub 2,0,2                     # T - 1
 fsel 4,3,2,4                   # x = +-0: T - 1 = -1
 fsel 0,5,0,2
 fsel 1,4,0,1
 blr
fl_k: .float 1.0, 1.0e15
