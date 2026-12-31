# the three programs of the test: culling program, r_model_skin, r_draw_lit
        .text
        .globl fig4_cull, fig4_skin, fig4_lit
fig4_cull: .incbin "@BO3@/build/wf2/attack_order4/src/part/live4/cull.bin"
        .balign 128
fig4_skin: .incbin "@BO3@/build/wf2/attack_order4/src/part/live4/r_model_skin.bin"
        .balign 128
fig4_lit: .incbin "@BO3@/build/wf2/attack_order4/src/part/live4/r_draw_lit.bin"
        .balign 128
