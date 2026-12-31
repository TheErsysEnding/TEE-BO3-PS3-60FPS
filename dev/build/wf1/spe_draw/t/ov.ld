OUTPUT_FORMAT("elf32-spu")
SECTIONS { .text 0x27000 : { t/ov.o(.data) } }
