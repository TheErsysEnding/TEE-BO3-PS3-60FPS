SECTIONS {
 . = 0x27000; .part0 : { *(.text.leaf) *(.text.rows) *(.text.cull_cell) . = ALIGN(16); *(.low) . = ALIGN(16); }
 . = 0x71a0; .part1 : { *(.text.fetch) . = ALIGN(16); *(.high) . = ALIGN(16); }
 /DISCARD/ : { *(.comment) *(.note*) }
}
