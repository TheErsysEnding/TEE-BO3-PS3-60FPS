/* free part of the local store of the jobs r_draw_depth and r_draw_lit_static_model: 27000 .. 3b000 */
OUTPUT_ARCH(spu)
ENTRY(start)
SECTIONS {
  . = 0x27000;
  .text : { KEEP(*(.head)) *(.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(128); _fend = .; }
  .bss : { *(.bss .bss.*) *(COMMON) }
  _end = .;
  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
ASSERT(_end <= 0x3b000, "too large")
ASSERT(_fend > 0x2b000 && _fend <= 0x2f000, "not two transfers")
