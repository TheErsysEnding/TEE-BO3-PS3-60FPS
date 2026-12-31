# stubs (128 bytes each) and common block of the changed effect programs of the SPEs, made by spe_fx/ov/mk.py from ov.c and places.py
# the job kernel loads the stub instead of the program; the stub fetches the block to local store 38b80, the block fetches the old program to 4000 and changes it there
.text
.balign 128
fx_block: .incbin "@BO3@/build/wf1/spe_fx/live/fx1.bin"
.balign 128
