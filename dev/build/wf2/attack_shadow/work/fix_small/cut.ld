ENTRY(_start)
SECTIONS { . = 0x27000; .text : { *(.entry) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) *(COMMON) . = ALIGN(16); } _size = . - 0x27000; ASSERT(_size <= 0x3600, "too long") /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame) } }
