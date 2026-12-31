    .section .init,"ax"
    .globl _start
_start:
    stqd $0,16($1)
    ai   $1,$1,-64
    brsl $0,main_
    ai   $1,$1,64
    lqd  $0,16($1)
    bi   $0
    .text
    .balign 8
    .globl oldcopy
oldcopy:
    andi $5,$5,-16
a4104:
    a    $5,$4,$5
    br   2f
1:  lqd  $2,0($4)
    ai   $4,$4,16
    stqd $2,0($3)
    ai   $3,$3,16
2:  ceq  $6,$4,$5
    brz  $6,1b
    bi   $0
    .globl a4104
