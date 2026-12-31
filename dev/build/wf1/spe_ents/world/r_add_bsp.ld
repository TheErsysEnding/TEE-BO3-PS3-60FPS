old_get = 0x76c8;
old_wait = 0x7170;
old_cull = 0x61c8;
old_flush = 0x48d0;
old_tail = 0x50a4;
SECTIONS {
 . = 0x4ab0; .part0 : { *(.text.entry) *(.text.a) *(.text.exit) . = ALIGN(4); }
 . = 0x40f8; .part1 : { *(.text.b) . = ALIGN(4); }
 . = 0x71b0; .part2 : { *(.rodata*) *(.data*) *(.text.c) . = ALIGN(4); }
 /DISCARD/ : { *(.comment) *(.note*) }
}
