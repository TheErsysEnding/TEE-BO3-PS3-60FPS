# made by attack_models_b/mkpart2b.py: the filter for the drawing jobs and its driver for the end of r_draw_lit (SPE code); filt_ref_*: the words with these jumps lie in the job programs and only tell them where the programs are
    .text
    .balign 128
    .globl filt_prog
filt_prog:
    .incbin "@BO3@/build/wf2/attack_models_b/part2/final/filt.bin"
    .globl lit_prog
lit_prog:
    .incbin "@BO3@/build/wf2/attack_models_b/part2/final/lit.bin"
    .globl filt_ref_bsp
    .set filt_ref_bsp, filt_prog + 0xfa70
    .globl filt_ref_sm
    .set filt_ref_sm, filt_prog + 0x33f0
    .globl filt_ref_depth
    .set filt_ref_depth, filt_prog + 0x9080
    .globl filt_ref_lit
    .set filt_ref_lit, lit_prog + 0xd0d0
