"""physglue.py: the resident words of nuge_physics that fetch the fast ways (overlay) and take them out again for an island that needs the whole heap"""
from asm import *
DEAD = (0xe768, 0xe838, 0x10ff8); SAME = 0x4d70; CALL = 0xe198; STATE = 0x11060; HEAP = 0x162c0; HEAPBASE = 0x18280; HEAPSIZE = 0x27ad0; TOP = 0x3f000; TAG = 30
AVOID = set(range(0xdf38, 0xe580, 4)) | set(range(0xe76c, 0xe7d8, 4)) | set(range(0xe83c, 0xe8a8, 4)) | set(range(0x10ffc, 0x11068, 4)) | set(range(0x4000, 0x4160, 4))
def glue(ovl, blk, ea, limit):
    """ovl = local store address of the overlay, two blocks of blk bytes at ea.  Result: {address: word}"""
    S = dict(OVL=ovl, BLK=blk, EA=ea, LIMIT=limit, STATE=STATE, HEAP=HEAP, FULL=HEAPSIZE, TAG=TAG, TAGM=1 << TAG)
    A = [('''
H: stqd r0,16(r1)        ; stands for the call of bf00 (fetches the first body of an island): same arguments, same result
 stqd r1,-32(r1)
 ai r1,r1,-32
 brsl r0,0xbf00
 lqd r21,352(r3)         ; bytes that this island needs at most (word made by the main processor)
 ila r22,LIMIT
 lqr r20,STATE
 clgt r23,r21,r22        ; -1 = needs the whole heap
 ceqi r24,r20,0          ; -1 = fast ways are not there
 xor r25,r23,r24
 brnz r25,ACT            ; small and not there: fetch them, big and there: take them out
FIN: lqr r26,HEAP        ; end of the heap for this island
 ila r27,OVL
 ila r28,FULL
 a r29,r26,r28
 cwd r31,4(r1)
 selb r30,r27,r29,r23
 lqd r0,48(r1)
 shufb r32,r30,r26,r31
 ai r1,r1,32
 stqr r32,HEAP
 bi r0
''', 0xe76c, 0xe7d8), ('''
ACT: brnz r24,LOAD
 il r20,8                ; old words
 brsl r0,OVL
 br FIN
LOAD: ila r33,OVL
 ilhu r34,EA@hi
 iohl r34,EA@lo
 il r35,2
 il r36,0
 il r37,BLK
 il r38,TAG
 il r39,0x40
L1: wrch 16,r33
 wrch 17,r36
 wrch 18,r34
 wrch 19,r37
 wrch 20,r38
 wrch 21,r39
 a r33,r33,r37
 a r34,r34,r37
 ai r35,r35,-1
 brnz r35,L1
 br WAIT
''', 0xe83c, 0xe8a8), ('''
WAIT: rdch r40,12
 ilhu r41,TAGM@hi
 il r42,2
 wrch 22,r41
 wrch 23,r42
 rdch r43,24
 wrch 22,r40
 sync                    ; new code came by a transfer
 il r20,4                ; new words
 brsl r0,OVL
 br FIN
''', 0x10ffc, 0x11060)]
    for src, at, e in A: S = asm(src, at, S, only=True)                                    # the names first
    R = {}
    for src, at, e in A:
        W, S = asm(src, at, S); assert at + 4 * len(W) <= e, 'too long: %x' % at
        for k, w in enumerate(W): R[at + 4 * k] = w
    R[STATE] = 0; F = {f: enc('br', imm=(SAME - f) >> 2) for f in DEAD}
    return F, R, {CALL: enc('brsl', rt=0, imm=(S['H'] - CALL) >> 2)}, S
def head(ovl, table):
    """first words of the overlay: r20 = 4 puts the new words in, 8 the old ones; table = [(address, new, old)]"""
    n = 16; T = ovl + 4 * n
    W, S = asm('''
 ila r51,TABLE
 lqr r52,TABLE
LOOP: ai r51,r51,16
 lqd r54,0(r52)
 rotqby r53,r52,r20
 cwd r55,0(r52)
 shufb r56,r53,r54,r55
 stqd r56,0(r52)
 lqd r52,0(r51)
 brnz r52,LOOP
 sync
 bi r0
''', ovl, {'TABLE': T}); assert len(W) <= n; W += [enc('nop')] * (n - len(W))
    for a, new, old in table: W += [a, new, old, 0]
    return W + [0, 0, 0, 0]
