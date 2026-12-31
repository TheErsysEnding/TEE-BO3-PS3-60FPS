old_flush = 0x4a08;
SECTIONS {
 . = 0x4b28; .part0 : { *(.text.entry) *(.text.a) *(.text.exit) . = ALIGN(16); *(.rodata*) *(.data*) . = ALIGN(4); }
 /DISCARD/ : { *(.comment) *(.note*) }
}
