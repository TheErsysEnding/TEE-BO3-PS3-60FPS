ENTRY(_start)
SECTIONS
{
  . = 0x4000;
  .text : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(128); }
  .bss : { *(.bss*) *(COMMON) }
  _end = .;
}
