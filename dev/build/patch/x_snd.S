# The sound system ends every picture with a walk over 1536 table entries of 344 bytes (28bd600) only to switch off those which
# were not used for five steps of its clock. Now the time of that walk is only noted (word SNDW, written at 5f520c) and an entry
# is checked when somebody asks for it; +340 (active) is read at a single place, 5f4ea0.
 .text
 .align 4
snd_ask: lwz 4,340(3)
 cmpwi 4,0
 beqlr
 lis 5,SNDW@ha
 lwz 5,SNDW@l(5)
 lwz 0,336(3)
 subf 5,0,5
 cmpwi 5,5
 blelr                         # used lately (or after the last walk)
 li 4,0
 stw 4,340(3)
 blr
