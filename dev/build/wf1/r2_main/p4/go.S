# go.S: only the way from the two waits to an_go of the part r2_anj, which stands at a fixed address behind this one (so the two waits can be switched alone)
 .text
 .globl _start
_start:
 .globl an_go2
an_go2: b adc0040
