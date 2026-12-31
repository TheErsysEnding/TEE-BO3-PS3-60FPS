# idle.S: polling of an SPE without a job (kernel of the job queue, LS 1838 and 18f8). Lies in the 112 zero bytes between the constants at 2700 and the list at 2780.
# K1: the number of waiting jobs is read first (getllar, one read of the line); the 64 bytes of the queue are only fetched when there is a job
# K2: in idle rounds the own queue of this SPE (never used) and SPURS are only asked in every eighth round; behind a job both are asked at once as before (1970 sets the number to 0)
 .text
 .global k1
k1: ai $3,$4,48             # queue address + 48 = number of jobs
 brsl $0,f1118
 ai $2,$80,-4
 brz $3,f18c0               # none: next queue
 lqd $6,112($2)
 il $5,64
 ila $3,0x2900
 rotqby $4,$6,$2
 brsl $0,fad0               # as before: the 64 bytes of the queue
 br f18a0
 .global p1
p1: lqr $2,ctr              # instead of 1870: own queue of this SPE: only in the first round behind a job and then in every eighth idle round
 andi $2,$2,7
 brnz $2,f1880
 brsl $0,f16d0
 br f1874
 .global q1
q1: lqr $4,ctr              # instead of 1bc0: no job found in this round, or SPURS wants this SPE for something else (then the number is 0: asked at once)
 ai $2,$4,1
 andi $4,$4,7
 stqr $2,ctr
 brnz $4,f1b74
 brsl $0,f1190
 br f1bc4
 nop
 nop
 .global ctr
ctr: .long 0,0,0,0
