SECTIONS {
 . = 0xb400; .part0 : { *(.text .text.*) . = ALIGN(16); *(.rodata .rodata.*) . = ALIGN(16); }
 /DISCARD/ : { *(.comment) *(.note*) }
}
