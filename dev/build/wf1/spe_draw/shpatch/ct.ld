SECTIONS { . = 0x4000; .text : { *(.init) *(.text*) *(.rodata*) *(.data*) } .bss : { *(.bss*) *(COMMON) } }
