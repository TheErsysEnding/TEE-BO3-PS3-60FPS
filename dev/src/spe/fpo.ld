/* place inside the job: upper part of its 64 KB buffer for the finished program (1ed80 .. 2ed80), of which a program never uses more than a few KB */
OUTPUT_ARCH(spu)
ENTRY(start)
SECTIONS {
  . = 0x20e00;
  .text : { KEEP(*(.head)) *(.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(16); }
  .bss : { *(.bss .bss.*) *(COMMON) }
  _end = .;
  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
ASSERT(_end <= 0x2ed80, "too large")
