SECTIONS {
 . = 0x4310; .part0 : { *(.text.leaf) *(.text.rows) *(.text.cull_cell) . = ALIGN(16); *(.low) . = ALIGN(16); }
 . = 0x8430; .part1 : { *(.text.fetch) . = ALIGN(16); *(.high) . = ALIGN(16); }
 /DISCARD/ : { *(.comment) *(.note*) }
}
