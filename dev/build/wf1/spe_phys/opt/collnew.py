"""collnew.py out.bin: nuge_physics_collision with its memory work rewritten IN PLACE (no new room):
 (b) results list: seven atomic operations (shared lock up, position, end, position up, lock down) become one: all fields stand in one line
 (c) next pair: the line of the list head is reserved once: head, record, new head
 (d) corners of a hull: all transfers are started, then one wait"""
import sys; sys.path.insert(0,'..')
from asm import *; from spuisa import words, dec; from lst import image; import struct, json
M = '''
; r3 = shared heap in main memory (+4 position, +8 end, +16 lock: 1 = free, +1 per reader, 0 = one owner), r4 = size, r5 = alignment.  Result: address
M: andi r6,r3,127
 ila r8,0x13900
 clgti r7,r6,108         ; the 20 bytes cross the end of the line: old way with the lock for one owner
 il r12,0
 andi r10,r3,-128
 il r13,128
 a r9,r8,r6
 il r14,0xd0
 ai r21,r9,4
 ai r22,r9,8
 ai r23,r9,16
 sfi r2,r5,0
 il r15,0xb4
 brnz r7,SLOW
L: wrch 16,r8
 wrch 17,r12
 wrch 18,r10
 wrch 19,r13
 wrch 20,r12
 wrch 21,r14
 rdch r16,27
 dsync
 lqd r17,0(r23)
 lqd r18,0(r21)
 lqd r19,0(r22)
 rotqby r17,r17,r23
 rotqby r7,r18,r21
 rotqby r19,r19,r22
 brz r17,L               ; one owner has it: look again
 a r20,r7,r5
 cwd r16,0(r21)
 ai r20,r20,-1
 and r11,r20,r2          ; start = position rounded up
 a r20,r11,r4            ; new position
 clgt r17,r20,r19
 shufb r20,r20,r18,r16
 brnz r17,SLOW           ; block is full: old way
 stqd r20,0(r21)
 dsync
 wrch 16,r8
 wrch 17,r12
 wrch 18,r10
 wrch 19,r13
 wrch 20,r12
 wrch 21,r15
 rdch r16,27
 brnz r16,L
 ori r3,r11,0
 bi r0
'''
P = '''
; r3 = address of the head of the list.  Result: head; the line stays reserved
PL: andi r6,r3,127
 ila r8,0x13900
 il r12,0
 andi r10,r3,-128
 il r13,128
 il r14,0xd0
 a r9,r8,r6
 wrch 16,r8
 wrch 17,r12
 wrch 18,r10
 wrch 19,r13
 wrch 20,r12
 wrch 21,r14
 rdch r16,27
 dsync
 lqd r7,0(r9)
 rotqby r3,r7,r9
 bi r0
; r3 = address of the head, r4 = new head.  Result 1 = done, 0 = somebody was faster
PS: andi r6,r3,127
 ila r8,0x13900
 il r12,0
 andi r10,r3,-128
 il r13,128
 a r9,r8,r6
 il r15,0xb4
 lqd r7,0(r9)
 cwd r11,0(r9)
 shufb r7,r4,r7,r11
 stqd r7,0(r9)
 dsync
 wrch 16,r8
 wrch 17,r12
 wrch 18,r10
 wrch 19,r13
 wrch 20,r12
 wrch 21,r15
 rdch r16,27
 ceqi r3,r16,0
 sfi r3,r3,0
 bi r0
'''
H = '''
; corners of a hull: r80 = header (64: word 2 number, word 3 address of the corners; 80: word 0 list of numbers), r84 = room for 12 bytes per corner
C: lqd r19,64(r80)
 lqd r25,80(r80)
 lqa r30,0x13a00
 rotqbyi r28,r19,8       ; number
 rotqbyi r15,r19,12      ; address of the corners
 cwd r29,8(r1)
 rotqbyi r31,r30,8       ; position in the heap
 il r81,0
 ai r31,r31,15
 ori r82,r84,0
 andi r31,r31,-16
 il r9,0
 brz r28,CE
C1: a r24,r25,r81
 a r14,r81,r81           ; index list: 2 bytes each (r81 = 2 * i)
 lqx r22,r25,r81
 ai r23,r24,14
 cwd r8,0(r82)
 rotqby r20,r22,r23
 lqd r7,0(r82)
 ilhu r21,0
 iohl r21,0xffff
 and r18,r20,r21
 a r17,r18,r18
 a r16,r17,r18
 shli r14,r16,2
 a r3,r15,r14            ; address of the corner
 andi r13,r3,15
 andi r12,r3,-16
 ai r11,r3,27
 a r10,r31,r13           ; where it will lie here
 andi r11,r11,-16
 shufb r7,r10,r7,r8
 sf r11,r12,r11
 stqd r7,0(r82)
 wrch 16,r31
 wrch 17,r9
 wrch 18,r12
 wrch 19,r11
 il r6,0x40
 wrch 20,r9
 a r31,r31,r11
 wrch 21,r6
 ai r81,r81,2
 ai r82,r82,12
 shli r14,r28,1
 cgt r27,r14,r81
 brnz r27,C1
 shufb r30,r31,r30,r29
 il r5,1
 stqa r30,0x13a00
 il r4,2
 wrch 22,r5
 wrch 23,r4
 rdch r2,24
 br C2B
CE: br 0xe50c
'''
H2 = '''
C2B: il r81,0
 ori r82,r84,0
C2: lqd r7,0(r82)
 rotqby r10,r7,r82       ; where the corner lies
 il r9,3
C3: lqd r6,0(r10)
 lqd r7,0(r82)
 rotqby r6,r6,r10
 cwd r8,0(r82)
 ai r10,r10,4
 shufb r7,r6,r7,r8
 ai r9,r9,-1
 stqd r7,0(r82)
 ai r82,r82,4
 brnz r9,C3
 lqx r12,r25,r81
 chx r13,r25,r81
 rotmi r14,r81,-1
 shufb r3,r14,r12,r13    ; corner i has number i now
 stqx r3,r25,r81
 ai r81,r81,2
 shli r14,r28,1
 cgt r27,r14,r81
 brnz r27,C2
 br 0xe50c
'''
def build():
    S = {'SLOW': 0x544c, 'HEAP': 0x13a00}; R = {}
    def put(src, at, end):
        nonlocal S
        W, S = asm(src, at, S); assert at + 4 * len(W) <= end, 'too long: %x %d words of %d' % (at, len(W), (end - at) // 4)
        for k, w in enumerate(W): R[at + 4 * k] = w
        return at + 4 * len(W)
    e1 = put(M, 0x4500, 0x45c8); e2 = put(P, 0x5398, 0x5448); print('free behind them: %x..45c8, %x..5448' % (e1, e2))
    S['C2B'] = 0xe490; e3 = put(H, 0xdfd8, 0xe0c8); e4 = put(H2, 0xe490, 0xe50c); R[0xe48c] = enc('br', imm=(S['C'] - 0xe48c) >> 2); print('hull: %x..e0c8, %x..e50c' % (e3, e4))
    R[0x5448] = enc('br', imm=(S['M'] - 0x5448) >> 2); R[0x5480] = enc('br', imm=(0x54a8 - 0x5480) >> 2)
    R[0x60a8] = enc('brsl', rt=0, imm=(S['PL'] - 0x60a8) >> 2); R[0x5bbc] = enc('brsl', rt=0, imm=(S['PS'] - 0x5bbc) >> 2)
    return R, S
def write(R, out):
    w = list(words(image('coll')))
    for a, x in R.items(): w[(a - 0x4000) >> 2] = x
    open(out, 'wb').write(struct.pack('>%dI' % len(w), *w))
if __name__ == '__main__':
    R, S = build(); write(R, sys.argv[1]); print(len(R), 'words')
