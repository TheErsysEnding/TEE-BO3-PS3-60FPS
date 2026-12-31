/* free part of the local store behind the job r_model_skin and the lead's buffer (1a000..1d000); the drawing jobs use the same area up to 33490 */
OUTPUT_ARCH(spu)
ENTRY(start)
SECTIONS {
  . = 0x1d000;
  .text : { KEEP(*(.head)) *(.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(16); }
  .bss : { *(.bss .bss.*) *(COMMON) }
  _end = .;
  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
ASSERT(_end <= 0x33000, "too large")
