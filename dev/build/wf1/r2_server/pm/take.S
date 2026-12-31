# take.S: shorter way of an SPE to its next job (kernel of the job queue, local store 2a00.., called at 1744 instead of 1540). Replaces nt.S, does in addition:
# jobs whose condition is not fulfilled yet (r_model_skin waits for a counter that the graphics chip writes) STAY in the queue. Before, every idle SPE took them out, looked (at most every 626 us at the counter itself) and put
# them back to the end: 50 transfers each time, round and round. Now an SPE looks along the queue without changing anything; when it finds a job that can run behind blocked ones, it takes this one and puts the
# blocked ones in front of it to the end of the queue in one go (this is where the old way puts them, too). If all are blocked it remembers first and last node: as long as they are the same, it does not look again.
# - queue:   first node := node of the job, number of jobs - 1 (if it lies in the same line; the last node is moved on if it hangs behind)
# - group:   waiting - 1, running + 1       (readers on the PPE read both words with one ld)
# - type:    waiting - 1, running + 1
# - e46480:  used node pushed to the free list, all jobs waiting - 1, running + 1
# A job without a program for the SPE and a search with a filter go the old way (1540).
# in: $81 = local store address of queue+8, $82 = copy of the queue struct (only its constant words are used), $80 = place for the job, $84 = filter, $0 = 1748, 32($1) = register 84 of 18f8 {0, time of the last question for a
# condition}, $87 / $88 = last fulfilled condition {address} / {value}. Registers 2..79 are free (the functions of the kernel called here use 2..31)
 .text
 .global tk
tk: brnz $84,f1540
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
 rdch $33,$ch8
 nor $33,$33,$33             # time, counts up
 brsl $2,ll
tk1: lqd $40,16($67)         # {-, -, first node, number}
 lqd $45,32($67)             # {last node, number, -, -}
 lqd $39,48($67)             # number of jobs
 il $3,64
 fsm $4,$68
 selb $39,$39,$3,$4          # not in this line: look at 64 jobs at most
 cgti $3,$39,0
 lqd $32,32($1)
 brz $3,f1810                # none: somebody else was faster
 rotqbyi $4,$32,4
 sf $4,$4,$33                # ticks since this SPE has asked for a condition
 ila $5,50000
 clgt $34,$4,$5              # it may ask again (as 19c8..19ec)
 lqr $6,shead
 lqr $7,stail
 lqr $8,scnt
 ceq $6,$6,$40
 ceq $7,$7,$45
 ceq $8,$8,$39
 rotqbyi $6,$6,8
 and $6,$6,$7
 gb $6,$6
 andi $6,$6,12
 ceqi $6,$6,12
 and $6,$6,$8
 andc $6,$6,$34
 brnz $6,f1810               # the same jobs as at the last look, all of them were blocked, and it is too early to ask again
 rotqbyi $41,$40,8           # first node (its job is already gone), its link = node with the next job
 ceq $35,$45,$41             # the last node hangs behind (is a node in front of the job that is taken)
 ori $4,$41,0
 brsl $2,g16
 ori $42,$3,0
 il $37,0                    # first and last blocked job
 il $36,0
 il $38,0                    # number of them
 brz $42,none
step: ila $3,nod              # node with its job
 wrch $ch16,$3
 wrch $ch17,$62
 wrch $ch18,$42
 il $4,144
 wrch $ch19,$4
 wrch $ch20,$62
 il $5,0x40
 wrch $ch21,$5
 brsl $2,tw
 lqr $43,nod+32              # {group, condition, value, definition}
 lqr $46,nod                 # link
 rotqbyi $47,$43,4
 rotqbyi $48,$43,8
 ceq $3,$47,$87
 ceq $4,$48,$88
 ceqi $5,$47,0
 and $3,$3,$4
 or $3,$3,$5
 brnz $3,ready               # no condition, or the one that was fulfilled last time (as 1990, 19c4)
 brz $34,blkd
 andi $5,$60,-128
 brsl $2,ll                  # is the queue still as it was read? Only then the node really is in the queue and the address in its job is a real one
 lqd $3,16($67)
 lqd $4,32($67)
 ceq $3,$3,$40
 ceq $4,$4,$45
 rotqbyi $3,$3,8
 and $3,$3,$4
 gb $3,$3
 andi $3,$3,12
 ceqi $3,$3,12
 brz $3,tk1
 il $34,0
 rotqmbyi $6,$33,-4
 stqd $6,32($1)              # time of this question
 ori $3,$47,0
 brsl $0,fbb0                # 4 bytes, as 19f4
 clgt $5,$48,$3              # value still too small (as 1a04)
 brnz $5,blkd
 ori $87,$47,0
 ori $88,$48,0
ready: lqr $43,nod+128        # {.., .., program, size}
 rotqbyi $44,$43,8
 shlqbyi $3,$81,0
 shlqbyi $4,$80,0
 ila $0,0x1748
 brz $44,f1540               # nothing for an SPE: the old way (goes to the end of the queue)
take: rotqbyi $46,$40,12
 ai $46,$46,1
 cwd $47,8($1)
 cwd $48,12($1)
 shufb $49,$42,$40,$47
 shufb $49,$46,$49,$48       # first node = node of the job, number + 1
 rotqbyi $51,$45,4
 fsm $50,$35
 ai $51,$51,1
 cwd $52,0($1)
 cwd $53,4($1)
 shufb $54,$42,$45,$52
 shufb $54,$51,$54,$53
 selb $54,$45,$54,$50        # the last node was in front of it: moved on
 lqd $55,48($67)             # {number of jobs, ..} (behind the buffer if it lies in the next line)
 lqr $56,cone
 a $55,$55,$56
 stqd $49,16($67)
 stqd $54,32($67)
 stqd $55,48($67)
 andi $5,$60,-128
 brsl $2,sc
 brz $7,got
 brsl $2,ll                  # somebody else changed the line
 lqd $57,16($67)
 lqd $58,32($67)
 ceq $3,$57,$40
 gb $3,$3
 andi $3,$3,3
 ceqi $3,$3,3
 brz $3,tk1                  # other first node: start again
 ceq $4,$58,$45              # the same first node: node, links and job are still right
 gb $4,$4
 andi $4,$4,12
 ceqi $4,$4,12
 ori $45,$58,0
 brnz $4,take
 brz $35,take                # the last node only moves away from the first
 br tk1
blkd: brnz $37,bl1
 ori $37,$42,0
bl1: ori $36,$42,0
 ai $38,$38,1
 ceq $3,$45,$42
 or $35,$35,$3
 ori $42,$46,0               # next one
 cgt $3,$39,$38
 brz $42,allb
 brnz $3,step
allb: stqr $40,shead          # nothing to run in this queue
 stqr $45,stail
 stqr $39,scnt
 br f1810
none: andi $5,$60,-128       # no next node: the queue is empty if its first node is still the same
 brsl $2,ll
 lqd $57,16($67)
 ceq $58,$57,$40
 gb $58,$58
 andi $58,$58,3
 ceqi $58,$58,3
 brz $58,tk1
 br f1810
got: lqr $3,nod+16            # the job
 lqr $4,nod+32
 lqr $5,nod+48
 lqr $6,nod+64
 lqr $7,nod+80
 lqr $8,nod+96
 lqr $9,nod+112
 lqr $10,nod+128
 stqd $3,0($80)
 stqd $4,16($80)
 stqd $5,32($80)
 stqd $6,48($80)
 stqd $7,64($80)
 stqd $8,80($80)
 stqd $9,96($80)
 stqd $10,112($80)
 stqr $82,f29c0              # queue of this job (as 1770)
 lqr $70,f2950               # other program than the one before: it is fetched now, while the counters are moved (tag 1). This job is run in any case, its condition is fulfilled
 ceq $71,$70,$44
 brnz $71,rap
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
rap: brz $37,cnt
 stqd $62,0($64)             # the blocked jobs in front of it go to the end: nodes $37 .. $36 as they are, link of the last one = 0
 ori $4,$36,0
 brsl $2,p4
ra1: ai $4,$60,32
 brsl $2,g16
 ori $49,$3,0                # {last node, number}
ra2: andi $5,$49,-128
 brsl $2,ll                  # line with its link
 andi $6,$49,0x70
 a $50,$6,$61
 ai $4,$60,32
 brsl $2,g16
 ceq $5,$3,$49               # still the last node: the link belongs to this queue
 gb $5,$5
 andi $5,$5,12
 ceqi $5,$5,12
 ori $49,$3,0
 brz $5,ra2
 lqd $52,0($50)              # {next, number}
 il $55,1
 ori $53,$52,0
 brnz $52,ra5                # it hangs behind: move it on, then again
 il $55,0
 rotqbyi $51,$52,4
 ai $51,$51,1
 cwd $3,0($1)
 cwd $4,4($1)
 shufb $52,$37,$52,$3
 shufb $52,$51,$52,$4
 stqd $52,0($50)
 andi $5,$49,-128
 brsl $2,sc
 brnz $7,ra1
 ori $53,$36,0
ra5: andi $5,$60,-128        # last node := $53, if nobody else has moved it
 brsl $2,ll
 lqd $51,32($67)
 ceq $3,$51,$49
 gb $3,$3
 andi $3,$3,12
 ceqi $3,$3,12
 brz $3,ra6
 rotqbyi $4,$51,4
 ai $4,$4,1
 cwd $6,0($1)
 cwd $8,4($1)
 shufb $51,$53,$51,$6
 shufb $51,$4,$51,$8
 stqd $51,32($67)
 brsl $2,sc
 brnz $7,ra5
ra6: brnz $55,ra1
cnt: lqd $69,16($80)          # group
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
 ori $4,$41,0
 brsl $2,p4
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
pr1: hbr prr,$59
 brsl $2,ll
 lqd $10,0($8)
 a $10,$10,$9
 stqd $10,0($8)
 brsl $2,sc
 brnz $7,pr1
prr: bi $59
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
at: hbr atr,$2
 wrch $ch16,$61
 wrch $ch17,$62
 wrch $ch18,$5
 wrch $ch19,$63
 wrch $ch20,$62
 wrch $ch21,$6
 rdch $7,$ch27
 dsync
atr: bi $2
# 16 bytes from address $4 -> $3 (over lnk)
g16: hbr g16r,$2
 wrch $ch16,$64
 wrch $ch17,$62
 wrch $ch18,$4
 il $3,16
 wrch $ch19,$3
 wrch $ch20,$62
 il $3,0x40
 wrch $ch21,$3
 wrch $ch22,$66
 il $3,2
 wrch $ch23,$3
 rdch $3,$ch24
 dsync
 lqd $3,0($64)
g16r: bi $2
# 4 bytes from lnk to address $4
p4: dsync
 wrch $ch16,$64
 wrch $ch17,$62
 wrch $ch18,$4
 il $3,4
 wrch $ch19,$3
 wrch $ch20,$62
 il $3,0x20
 wrch $ch21,$3
# wait for the transfers with tag 0
tw: hbr twr,$2
 wrch $ch22,$66
 il $6,2
 wrch $ch23,$6
 rdch $6,$ch24
 dsync
twr: bi $2
# at 1338 instead of 11b8 ($3 program, $4 size): the program is already on its way
 .global ld
ld: lqr $5,early
 brz $5,f11b8
 il $6,2
 wrch $ch22,$6
 wrch $ch23,$6
 rdch $6,$ch24
 dsync
 il $7,0
 stqr $7,early
 ceq $6,$5,$3
 brz $6,f11b8
 ori $3,$4,0
 br fa40
#ifdef KN
# polling of an SPE without a job. at 189c: the number of waiting jobs is read first; the 64 bytes of the queue are not fetched any more, only their three constant words are used
 .global k1
k1: ori $40,$4,0
 ai $3,$4,48
 brsl $0,f1118
 brz $3,f18c0                # none: next queue
 lqa $41,0x3800
 ai $41,$41,0x20             # +8: free list
 cwd $42,8($1)
 shufb $43,$41,$40,$42
 ai $44,$40,8
 rotqbyi $44,$44,8           # +40: queue+8
 stqr $43,f2900
 stqr $44,f2920
 br f18a0
# at 1870: the own queue of this SPE (never used by the game, its number is 0 after hours): only in every eighth idle round
 .global p1
p1: lqr $2,ctr
 andi $2,$2,7
 ceqi $2,$2,7
 brz $2,f1880
 brsl $0,f16d0
 br f1874
# at 1bc0: no job in this round: SPURS is asked at once behind a job, then in every eighth idle round (1970 sets the low bits of the number to 0)
 .global q1
q1: lqr $4,ctr
 ai $2,$4,1
 andi $4,$4,7
 stqr $2,ctr
 brnz $4,f1b74
 brsl $0,f1190
 br f1bc4
#endif
 .balign 16
 .global cone
cone: .long -1,0,0,0
cpair: .long -1,1,0,0
cglo: .long 0,0,-1,1
 .global early
early: .long 0,0,0,0
shead: .long 0,0,0,0
stail: .long 0,0,0,0
scnt: .long 0,0,0,0
 .global ctr
ctr: .long 0,0,0,0
lnk: .long 0,0,0,0
nod: .space 144
 .balign 128
 .global buf
buf: .space 144
 .global end
end:
