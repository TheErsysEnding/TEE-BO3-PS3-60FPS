ENTRY(_start)
SECTIONS { . = 0x27000; .text : { *(.entry) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(128); *(.bss .bss.*) *(COMMON) . = ALIGN(128); } _size = . - 0x27000; _size2 = _size - 0x4000; .lbuf : { *(.lbuf) } ASSERT(. <= 0x2bd00, "too long") /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame) } }
