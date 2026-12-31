/* local store of the job r_draw_lit at its end: 24680..27000 = work memory of the job, 5600..13e00 = code that is not needed any more (exitpath.py) */
OUTPUT_ARCH(spu)
ENTRY(lit)
SECTIONS {
  . = 0x24800;
  .text : { *(.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(128); _fend = .; }
  .bss : { *(.bss .bss.*) *(COMMON) }
  _end = .;
  .low 0x6000 (NOLOAD) : { _low = .; *(.low) . = ALIGN(128); _lend = .; }
  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
ASSERT(_end <= 0x27000, "too large")
ASSERT(_lend <= 0xe000 && _lend > 0xa000, "too large (low)")
