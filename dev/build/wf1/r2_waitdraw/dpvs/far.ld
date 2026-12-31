SECTIONS { . = 0x27000; .text : { *(.text .text.*) . = ALIGN(16); *(.rodata .rodata.*) *(.data .data.* .bss .bss.*) . = ALIGN(16); } /DISCARD/ : { *(.comment) *(.note*) } }
