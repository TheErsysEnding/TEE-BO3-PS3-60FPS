/* the whole changed program of the figures jobs (124 KB, for the test in the running game) and the extension that it fetches at the start of every job */
    .text
    .globl _start
_start:
    .globl figcache
figcache:
    .incbin "@BO3@/build/wf1/r2_waitscene/cache/img.bin"
    .balign 1024
    .globl figext
figext:
    .incbin "@BO3@/build/wf1/r2_waitscene/cache/ext.bin"
