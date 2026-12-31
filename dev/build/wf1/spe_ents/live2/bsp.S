/* r_add_bsp with the new main loop, the whole changed program */
    .text
    .balign 128
bsp_image: .incbin "@BO3@/build/wf1/spe_ents/live2/bsp1.bin"
    .balign 128
