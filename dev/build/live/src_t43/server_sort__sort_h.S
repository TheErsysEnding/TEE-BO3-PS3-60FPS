# sort_h.S - entry of the quicker sort of the contacts (sort.c).  73e564: "bl 73e178" becomes "bl an_sort".  
# SORTW = address of a switch word in memory (0 there = the original), --defsym SORTW=0 = always on
 .text
 .globl an_sort
an_sort:
 .if SORTW
 lis 11,SORTW@ha; lwz 11,SORTW@l(11); cmpwi 11,0; beq- 9f
 .endif
 cmpwi 1,4,1; cmpwi 6,4,24; blelr- 1; bgt- 6,9f
 mflr 0; std 3,48(1); std 4,56(1); std 0,16(1); stdu 1,-112(1)
 bl an_so
 addi 1,1,112; cmpwi 3,0; ld 0,16(1); mtlr 0; beqlr+
 ld 3,48(1); ld 4,56(1)
9: b a73e178
