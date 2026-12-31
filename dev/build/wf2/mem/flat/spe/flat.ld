ENTRY(go)
SECTIONS
{
  . = 0x27000;
  .text : { *(.head) *(.go) *(.text*) *(.rodata*) *(.data*) . = ALIGN(128); }
  .bss : { *(.bss*) *(COMMON) }
  _end = .;
}
