old_consts = 0x7ef0;
old_lights = 0x6188;
old_default = 0x7dc0;
old_box = 0x6690;
old_eval168 = 0x67e0;
SECTIONS {
 . = 0x4af0; .part0 : { *(.text.a) . = ALIGN(4); }
 . = 0x68f0; .part1 : { *(.text.b) *(.text.low1) . = ALIGN(16); *(.rodata*) *(.data*) . = ALIGN(4); }
 . = 0x8168; .part2 : { *(.text.c) . = ALIGN(4); }
 /DISCARD/ : { *(.comment) *(.note*) }
}
