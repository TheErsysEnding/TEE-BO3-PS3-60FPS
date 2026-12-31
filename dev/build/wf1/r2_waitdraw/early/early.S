# places of early.c. WORK: words sw, nmod0, act, f0, m0, f1, m1
# three jumps go into our own build: put the names of the final build here (these addresses are zm_t35s)
 .macro ADDJOB
 b ad20100                     # ja_378 of leaf_sys_jobadd = what the place 43eb24 called
 .endm
 .macro FILLWAIT
 b adc3c3c                     # wait with fill = what the place 41e8cc called
 .endm
 .macro HSEEN
 b ad26d54                     # h_seen of attack_render_loops = where the place 3e94b0 jumped
 .endm
 .machine ppc64
 .text
 .globl _start
_start: nop
 .globl .o_fig
.o_fig: b a40adb0
 .globl .o_mod
.o_mod: b a40ad5c
 .globl .o_wait
.o_wait: b a61e640
 .globl .o_lists
.o_lists: b a3e8050
 .globl .o_flag
.o_flag: b a621b54
 .globl .o_add
.o_add: b a61e514
 .globl h_post
h_post:                        # 43eb24 instead of bl 61e378: main issues fx_post_update; all models that are in the scene now are complete before 41e8cc
 lis 11,WORK@ha
 addi 11,11,WORK@l
 lwz 12,4(11)
 cmpwi 12,0
 li 12,-1
 bne- 1f
 lis 12,0x1bf461c@ha
 lwz 12,0x1bf461c@l(12)
 addi 12,12,1
1: stw 12,4(11)
 ADDJOB
 .macro frame to, view
 mflr 0
 std 0,16(1)
 stdu 1,-128(1)
 std 3,112(1)
 mr 3,\view
 bl \to
 ld 3,112(1)
 addi 1,1,128
 ld 0,16(1)
 mtlr 0
 .endm
 .globl h_first
h_first:                       # 41e8cc instead of the wait for fx_update_portalled (r3), r20 view
 lis 11,WORK@ha
 lwz 11,WORK@l(11)
 cmpwi 11,0
 beq+ 1f
 frame .first,20
1: FILLWAIT
 .macro notact to
 lis 11,(WORK+8)@ha
 lwz 11,(WORK+8)@l(11)
 cmpwi 7,11,0
 beq+ 7,\to
 .endm
 .globl h_second
h_second:                      # 41e9b4 instead of bl 3e93ec, r3 view
 notact 1f
 frame .second,3
1: b a3e93ec
 .globl h_seen
h_seen:                        # 3e94b0: figures and models are done
 notact 1f
 b a3e9c04
1: HSEEN
 .globl h_lists
h_lists:                       # 41e9dc instead of bl 3e8050: the lists were begun in the first pass
 notact 1f
 blr
1: b a3e8050
 .globl h_rest
h_rest:                        # 41e9f0 instead of bl 3e8480, r3 view
 notact 1f
 frame .rest,3
 blr
1: b a3e8480
