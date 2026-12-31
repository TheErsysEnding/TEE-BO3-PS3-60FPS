# pre2.S: two of the hint stubs in front of loops over the objects of the picture (src/patch/pre.S), with the lines that were missing
# place d86a4 (b l_d86)  -> b fig_d86: + line 600 of the object, d7ad0 waited 98 us per picture for it
# place 14ffec (b l_14f) -> b fig_14f: + lines 720, 840, 1588 of the object and the rest of the entry (376 bytes) in the list
 .set NUMB,11936
.macro ENT t,b,e,k              # t = object of entry i+k, e = list + 376 * i
 lis \b,0xf3
 lwz \t,NUMB+376*(\k)(\e)
 lwz \b,0x73fc(\b)
 clrlwi \t,\t,21
 mulli \t,\t,1592
 add \t,\t,\b
.endm
.macro TOUCH t,b,off
 li \b,\off
 dcbt \t,\b
.endm
 .globl fig_d86
fig_d86:
 li 3,NUMB+376*11
 dcbt 18,3
 ENT 3,4,18,6
 TOUCH 3,4,600
 TOUCH 3,4,951
 TOUCH 3,4,1500
 TOUCH 3,4,1588
 lis 3,243
 b ad86a8
 .globl fig_14f
fig_14f:
 li 3,NUMB+376*8
 dcbt 15,3
 li 4,NUMB+376*3+128
 li 3,NUMB+376*3+256
 dcbt 15,4
 dcbt 15,3
 ENT 3,4,15,3
 TOUCH 3,4,436
 TOUCH 3,4,592
 TOUCH 3,4,720
 TOUCH 3,4,840
 TOUCH 3,4,951
 TOUCH 3,4,1588
 addic 26,15,11936
 b a14fff0
