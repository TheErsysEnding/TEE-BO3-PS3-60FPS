# load.S: loader in the 112 zero bytes at 2710 (between the constants at 2700 and the list at 2780), called at a34 instead of 1c18: fetches the new code (take.S) to 2a00, then goes on as before
 .text
 .global ld0
ld0: ilhu $5,EAH
 iohl $5,EAL
 ila $6,0x2a00
 il $7,0
 il $8,SIZE
 il $9,0x40
 il $10,1
 il $11,2
 wrch $ch16,$6
 wrch $ch17,$7
 wrch $ch18,$5
 wrch $ch19,$8
 wrch $ch20,$7
 wrch $ch21,$9
 wrch $ch22,$10
 wrch $ch23,$11
 rdch $12,$ch24
 sync
 br f1c18
 .balign 16
