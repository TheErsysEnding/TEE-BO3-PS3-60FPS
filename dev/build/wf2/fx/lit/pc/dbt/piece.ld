/* local store places of the job r_draw_lit */
get = 0x21798; prep = 0x16fd0; draw = 0x15218; LOADED = 0x331d0; RETC = 0x1bf14; JOINY = 0x1b588; JOINN = 0x1b458; RETM = 0x1b4b4;
SECTIONS {
    . = 0x34000;
    .text : { *(.first) *(.text) *(.text.*) *(.rodata) *(.rodata.*) *(.data) . = ALIGN(16); *(.bss) *(COMMON) . = ALIGN(128); }
    buf = .;
    /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame) }
}
