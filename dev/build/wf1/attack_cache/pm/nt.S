# nt.S: shorter way of an SPE to its next job (kernel of the job queue, local store 2a00.., called at 1744 instead of 1540)
# As before: one job is taken from the front of the queue, its 128 bytes are copied, the used up node goes back to the free list, five counters are moved. New is only that everything that lies in one line of 128 bytes
# - it is changed by ONE atomic access (getllar .. putllc) instead of two to five one after the other:
#   - queue:   first node := next, number of jobs - 1 (if it lies in the same line; the last node is moved on if it hangs behind)
#   - group:  waiting - 1, running + 1       (readers on the PPE read both words with one ld)
#   - type:    waiting - 1, running + 1
#   - e46480: used node pushed to the free list, all jobs waiting - 1, running + 1
# A job without a program for the SPE and a search with a filter go the old way (1540).
# in: $81 = local store address of queue+8, $82 = copy of the queue struct (only its constant words are used), $80 = place for the job, $84 = filter, $0 = 1748. Registers 2..79 are free (the functions of the kernel called here use 2..31)
 .text
 .global nt
nt: brnz $84,f1540
 lqd $60,0($82)              # address of the queue
 ila $61,buf
 il $62,0
 il $63,128
 ila $64,lnk
 andi $65,$60,127
 il $66,1
 andi $5,$60,-128            # its line
 a $67,$61,$65               # the queue in the buffer
 cgti $68,$65,0x4f           # number of jobs lies in the next line
 brsl $2,ll
 lqd $40,16($67)             # {-, -, first node, number}
nt2: lqd $55,48($67)          # number of jobs, if it lies in this line: 0 -> somebody else was faster
 or $55,$55,$68
 rotqbyi $41,$40,8            # first node (its job is already gone), its link = node with the next job
 brz $55,f1810
 wrch $ch16,$64
 wrch $ch17,$62
 wrch $ch18,$41
 il $4,16
 wrch $ch19,$4
 wrch $ch20,$62
 il $5,0x40
 wrch $ch21,$5
 brsl $2,tw
 lqd $42,0($64)              # next node
 brz $42,none
 ai $3,$42,16
 wrch $ch16,$80              # the job
 wrch $ch17,$62
 wrch $ch18,$3
 wrch $ch19,$63
 wrch $ch20,$62
 wrch $ch21,$5
 brsl $2,tw
 lqd $43,112($80)            # {.., .., program, size}
 rotqbyi $44,$43,8
 shlqbyi $3,$81,0
 shlqbyi $4,$80,0
 brz $44,f1540               # nothing for an SPE: the old way (goes to the end of the queue)
take: lqd $45,32($67)        # {last node, number, -, -}
 rotqbyi $46,$40,12
 ai $46,$46,1
 cwd $47,8($1)
 cwd $48,12($1)
 shufb $49,$42,$40,$47
 shufb $49,$46,$49,$48       # first node = next, number + 1
 ceq $50,$45,$41             # the last node hangs behind (is the used up one): it is the next one too
 fsm $50,$50
 rotqbyi $51,$45,4
 ai $51,$51,1
 cwd $52,0($1)
 cwd $53,4($1)
 shufb $54,$42,$45,$52
 shufb $54,$51,$54,$53
 selb $54,$45,$54,$50
 lqd $55,48($67)             # {number of jobs, ..} (behind the buffer if it lies in the next line)
 lqr $56,cone
 a $55,$55,$56
 stqd $49,16($67)
 stqd $54,32($67)
 stqd $55,48($67)
 andi $5,$60,-128
 brsl $2,sc
 brz $7,got
 brsl $2,ll                  # somebody else changed the line: first node still the same -> job and link are still right
 lqd $57,16($67)
 ceq $58,$57,$40
 gb $58,$58
 andi $58,$58,3
 ceqi $58,$58,3
 ori $40,$57,0
 brnz $58,take
 br nt2
none: andi $5,$60,-128       # no next node: the queue is empty if its first node is still the same
 brsl $2,ll
 lqd $57,16($67)
 ceq $58,$57,$40
 gb $58,$58
 andi $58,$58,3
 ceqi $58,$58,3
 ori $40,$57,0
 brz $58,nt2
 br f1810
got: stqr $82,f29c0          # queue of this job (as 1770)
#ifdef EARLY
 lqr $70,f2950               # other program than the one before: it is fetched now, while the counters are moved (tag 1); not for jobs with a condition, they may be given back
 ceq $71,$70,$44
 brnz $71,cnt
 lqd $72,16($80)
 rotqbyi $72,$72,4
 brnz $72,cnt
 stqr $62,f2950
 stqr $44,early
 rotqbyi $73,$43,12
 ai $5,$73,15
 andi $5,$5,-16
 rotqmbyi $4,$44,-4
 il $3,0x4000
 il $6,1
 il $7,0x40
 brsl $0,f2040
cnt:
#endif
 lqd $69,16($80)             # group
 brz $69,typ
 brsl $59,pr
typ: lqd $69,0($80)
 rotqbyi $69,$69,12
 ai $69,$69,24               # counters of the type
 brsl $59,pr
 lqa $74,0x3800              # e46480
 ori $5,$74,0
 brsl $2,ll
 lqd $75,32($61)             # {first free node, number, ..}
gl1: stqd $75,0($64)         # the used up node points to it
 wrch $ch16,$64
 wrch $ch17,$62
 wrch $ch18,$41
 il $4,4
 wrch $ch19,$4
 wrch $ch20,$62
 il $5,0x20
 dsync
 wrch $ch21,$5
 brsl $2,tw
gl2: rotqbyi $76,$75,4
 ai $76,$76,1
 cwd $52,0($1)
 cwd $53,4($1)
 shufb $77,$41,$75,$52
 shufb $77,$76,$77,$53
 lqd $78,80($61)             # {.., .., waiting, running} of all jobs
 lqr $79,cglo
 a $78,$78,$79
 stqd $77,32($61)
 stqd $78,80($61)
 ori $5,$74,0
 brsl $2,sc
 brz $7,fin
 brsl $2,ll
 lqd $77,32($61)
 ceq $78,$77,$75
 ori $75,$77,0
 brnz $78,gl2
 br gl1
fin: brz $68,f1800
 ai $3,$60,48
 brsl $0,fe30                # number of jobs in the queue, other line
 br f1800
# pair of counters at $69: waiting - 1, running + 1 (link $59)
pr: andi $3,$69,15
 ceqi $4,$3,12
 brnz $4,pr2
 andi $5,$69,-128
 andi $6,$69,0x70
 a $8,$6,$61
 lqr $9,cpair
 sfi $3,$3,0
 rotqby $9,$9,$3
pr1: brsl $2,ll
 lqd $10,0($8)
 a $10,$10,$9
 stqd $10,0($8)
 brsl $2,sc
 brnz $7,pr1
 bi $59
pr2: ai $3,$69,4             # the two words lie in different quadwords: one after the other as before (does not happen: all are on 8 byte borders)
 brsl $0,fc18
 ori $3,$69,0
 brsl $0,fe30
 bi $59
# atomic access of the line $5 with the buffer: ll = getllar, sc = putllc ($7 = 0: done). link $2
sc: il $6,0xb4
 dsync
 br at
ll: il $6,0xd0
at: wrch $ch16,$61
 wrch $ch17,$62
 wrch $ch18,$5
 wrch $ch19,$63
 wrch $ch20,$62
 wrch $ch21,$6
 rdch $7,$ch27
 dsync
 bi $2
# wait for the transfer with tag 0
tw: wrch $ch22,$66
 il $6,2
 wrch $ch23,$6
 rdch $6,$ch24
 dsync
 bi $2
#ifdef EARLY
# at 1338 instead of 11b8 ($3 program, $4 size): the program is already on its way
 .global ld
ld: lqr $5,early
 brz $5,f11b8
 il $6,2
 wrch $ch22,$6
 wrch $ch23,$6
 rdch $6,$ch24
 il $7,0
 stqr $7,early
 ceq $6,$5,$3
 brz $6,f11b8
 ori $3,$4,0
 br fa40
#endif
 .balign 16
cone: .long -1,0,0,0
cpair: .long -1,1,0,0
cglo: .long 0,0,-1,1
 .global early
early: .long 0,0,0,0
lnk: .long 0,0,0,0
 .balign 128
 .global buf
buf: .space 144
 .global end
end:
