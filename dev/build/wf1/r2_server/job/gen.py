"""gen.py: writes the job adder (our part leaf_sys_jobadd) in several forms out of one description. All forms do the same atomic operations with the same values, all of them before the
job becomes visible except the pointer to the last node; only the ORDER of the counters and the moment when a line is asked for differ.
pf   0 nothing, 1 dcbt, 2 dcbtst, 3 a store of the value that stands there already into the line (free list e464e0 = 0, queue +56 = 0, type +36 = 0: words that nobody uses; a store asks for
     the line exclusively and does not hold up the thread): lines of the free list, queue, type at the start, second line of the node and the last node of the queue while the link is on its way
rd   1 = first read head and link of the free list, then ldarx / stdcx. close together (as the game does it), 0 = ldarx, link, stdcx.
grp  1 = the number of all waiting jobs (e464d8, same line as the free list) is raised directly behind the taking of the node
cl   1 = the number of jobs of the queue is raised LAST, behind the pointer to the last node (same line in the queues e46790, e46810, e46890: one exclusive access instead of two, and nobody looks into the queue before the job is there)
pf   4 = as 3, but the line of the queue is only asked for reading
ovl  1 = the lwarx of the next counter starts while the stwcx. of the one before is on its way
text(name, end) = the function body; r3 definition, r4 arguments, r5 group, r6 queue, r7 condition; end = lines at the end (r3 = flags of the queue)"""
P={1:'dcbt',2:'dcbtst'}
OLD_END=' andi. 0,3,0x102\n beqlr                      # queue for the SPEs only\n b a19158\n'
def text(n,pf=0,rd=0,grp=0,ovl=0,end=OLD_END,big=True,cl=0):
    o=[]; A=o.append; L=lambda x:'.L%s_%s'%(n,x); Z={k:L(k) for k in 'old q q1 pop p2 g popf c big fill df allf long args 90 11 t gr a qc 5 6 7 help group ty al qu 91 92 93 94 94b 15 16 95 96 97 af2 h1 h2'.split()}
    F=lambda s,**k:A(s.strip('\n')%dict(Z,**k))
    if pf in P: F(' lis 11,0xe4\n addi 11,11,0x6480\n %(p)s 0,11                 # line of the free list and of the number of all jobs',p=P[pf])
    if pf in(3,4): F(' lis 11,0xe4\n li 0,0\n addi 11,11,0x6480\n stw 0,96(11)               # e464e0: not used by anybody; asks for the line of the free list')
    F(''' lwz 8,4(3)          # bytes of arguments
 lwz 9,0(3)                 # type
 lwz 10,20(3)               # queue of the definition
 rlwinm 0,4,0,20,31
 cmpwi 1,6,0
 cmpwi 5,8,0
 cmplwi 7,0,0xfa0
 cmpwi 0,10,0''')
    if pf in P: F(' li 0,24\n %(p)s 9,0',p=P[pf])
    if pf in(3,4): F(' li 0,0\n stw 0,36(9)                # not used, 0 in all 56 types: line of the counters of the type')
    F(''' lwz 12,12(9)
 beq- 5,%(old)s
 bgt- 7,%(old)s
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,%(q)s
 mr 6,10
 bne 0,%(q)s
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,%(q1)s
 beq 0,%(q)s
 addi 6,6,0x6750-0x6810     # both
 b %(q)s
%(q1)s: addi 6,6,0x67d0-0x6810   # function for the PPE
%(q)s:''')
    if pf in P: F(' li 0,48\n %(p)s 6,0\n li 0,32\n %(p)s 6,0',p=P[pf])
    if pf==3: F(' stw 0,56(6)                # not used: line of the number of jobs in the queue\n li 8,32\n dcbt 6,8') if 0 else F(' li 0,0\n li 8,32\n stw 0,56(6)                # not used: line of the number of jobs in the queue\n dcbt 6,8')
    if pf==4: F(' li 0,32\n dcbt 6,0')
    ask=P.get(pf,'dcbt')
    if rd:
        F('''%(pop)s: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 %(p)s 11,8                  # second line of the node
 beq- %(old)s
 ld 0,0(11)                 # the node behind it (often not in the cache)''',p=ask)
        if pf: F(' ld 8,32(6)                 # {last node, number}: its line comes at the same time\n srdi 8,8,32\n %(p)s 0,8',p=ask)
        F('''
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
%(p2)s: ldarx 8,0,10
 cmpd 8,12
 bne- %(pop)s
 stdcx. 0,0,10''')
        back=Z['p2']
    else:
        F(''' lwz 10,8(6)              # {first free node, number}
 li 8,143
%(pop)s: ldarx 12,0,10
 srdi 11,12,32
 addi 12,12,1
 cmpwi 11,0
 %(p)s 11,8                  # second line of the node
 beq- %(old)s
 ld 0,0(11)
 rldimi 0,12,0,32           # {the one behind it, number+1}
 stdcx. 0,0,10
 cmpwi 1,7,0''',p=ask); back=Z['pop']
    if grp and ovl: F(' lis 8,0xe4\n addi 8,8,0x64d8\n%(g)s: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now\n bne- %(popf)s\n addi 10,10,1\n stwcx. 10,0,8')
    else: F(' bne- %(b)s',b=back)
    if grp and not ovl: F(' lis 8,0xe4\n addi 8,8,0x64d8\n%(g)s: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now\n addi 10,10,1\n stwcx. 10,0,8\n bne- %(g)s')
    F('''# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,%(c)s                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
%(c)s:''')
    if big: F(' bgt 6,%(big)s')
    gx=grp and ovl
    F('''%(fill)s:
 li 0,0
 stw 3,44(11)
 addi 3,3,8
%(d)s lwarx 10,0,3               # counter of the definition; what follows runs while it is on its way
%(gf)s stw 0,0(11)                # nothing behind this node (its number stays)
 stw 0,16(11)
 stw 12,20(11)
 stw 0,24(11)
 stw 9,28(11)
 stw 5,32(11)
 stw 8,36(11)
 stw 7,40(11)
 lvsl 0,0,4
 lvx 1,0,4
 bgt 7,%(long)s
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
%(args)s: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
 lwz 7,16(9)
 lis 4,0x255
 cntlzw 0,8
 addi 4,4,0x2200
 srwi 0,0,5
 stw 8,136(11)
 addic 0,0,-1
 stw 4,52(11)
 and 7,7,0
 lis 4,0xe1
 stw 7,140(11)
 addi 4,4,0x3740
 stw 4,56(11)
 addi 4,4,0x80
 stw 4,60(11)
 addi 9,9,24
 cmpwi 1,5,0
 addi 0,10,1
 lis 4,0xe4
 addi 7,6,48
 addi 4,4,0x64d8
 stwcx. 0,0,3
 stw 10,48(11)''',d=(Z['df']+':') if gx else '',gf=(' bne- 0,%s\n'%Z['allf']) if gx else '')
    if not ovl:
        F(' bne- %(90)s\n%(11)s: beq 1,%(t)s\n%(gr)s: lwarx 10,0,5\n addi 10,10,1\n stwcx. 10,0,5\n bne- %(gr)s')
        for k,r in [('t','9')]+([] if grp else [('a','4')]): F('%(l)s: lwarx 10,0,%(r)s\n addi 10,10,1\n stwcx. 10,0,%(r)s\n bne- %(l)s',l=Z[k],r=r)
        if cl: F(' lwz 12,40(6)')
        else: F('%(qc)s: lwarx 10,0,7\n addi 10,10,1\n stwcx. 10,0,7\n lwz 12,40(6)\n bne- %(qc)s')
        F(''' addi 9,12,24               # {last node, number}
%(5)s: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- %(5)s
 bne- 1,%(help)s
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- %(5)s
%(6)s: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- %(7)s
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- %(6)s
%(7)s: lwz 3,52(6)''')
        if cl: F(' addi 8,6,48\n%(qc)s: lwarx 10,0,8            # now the number of jobs: the line is ours\n addi 10,10,1\n stwcx. 10,0,8\n bne- %(qc)s')
        A(end.rstrip('\n'))
        F('%(90)s: lwarx 10,0,3\n addi 0,10,1\n stwcx. 0,0,3\n stw 10,48(11)\n bne- %(90)s\n b %(11)s'); hb=Z['5']
    else:
        F(' bne 1,%(group)s\n%(ty)s: lwarx 10,0,9            # type\n bne- %(91)s\n addi 10,10,1\n stwcx. 10,0,9'); last='92'
        if not grp: F('%(al)s: lwarx 10,0,4            # all jobs\n bne- %(92)s\n addi 10,10,1\n stwcx. 10,0,4'); last='93'
        F('''%(qu)s: lwarx 10,0,7            # queue
 lwz 12,40(6)
 bne- %(f)s
 addi 10,10,1
 stwcx. 10,0,7
 addi 9,12,24
 ld 7,0(9)
%(15)s: srdi 8,7,32
 ldarx 5,0,8
 bne- %(94)s
%(5)s: ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- %(16)s
 bne- 1,%(help)s
 addi 5,5,1
 rldimi 5,11,32,0
 addi 10,7,1
 stdcx. 5,0,8               # now the job is in the queue
 rldimi 10,11,32,0
 ldarx 4,0,9
 bne- %(16)s
%(6)s: cmpd 4,7
 bne- %(7)s
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- %(95)s
%(7)s: lwz 3,52(6)''',f=Z[last]); A(end.rstrip('\n'))
        F('''%(16)s: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8
 b %(5)s
%(95)s: ldarx 4,0,9
 b %(6)s
%(91)s: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- %(91)s
 cmpw 0,0
 b %(ty)s
%(92)s: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- %(92)s
 cmpw 0,0
 b %(n2)s''',n2=Z['al'] if last=='93' else Z['qu'])
        if last=='93': F('%(93)s: lwarx 10,0,4\n addi 10,10,1\n stwcx. 10,0,4\n bne- %(93)s\n cmpw 0,0\n b %(qu)s')
        F('''%(94)s: addi 7,6,48
%(94b)s: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 bne- %(94b)s
 ld 7,0(9)
 cmpw 0,0
 b %(15)s
%(group)s: bne- %(97)s
%(96)s: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- %(96)s
 cmpw 0,0
 b %(ty)s
%(97)s: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- %(97)s
 b %(96)s'''); hb=Z['16']
        if gx: F('''%(popf)s: %(re)s
%(allf)s: lis 0,0xe4             # the number of all jobs was not raised: do it now, then the counter of the definition again
 ori 0,0,0x64d8
%(af2)s: lwarx 10,0,0
 addi 10,10,1
 stwcx. 10,0,0
 bne- %(af2)s
 li 0,0
 cmpw 0,0
 b %(df)s''',re='b '+Z['pop'] if rd else 'li 8,143\n lwz 10,8(6)\n b '+Z['pop'])
    F('''%(help)s: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
%(h1)s: ldarx 5,0,9
 cmpd 5,7
 bne- %(h2)s
 stdcx. 10,0,9
 bne- %(h1)s
%(h2)s: b %(hb)s
%(long)s: addi 4,4,16
 lvx 2,0,4
 addi 4,4,16
 lvx 3,0,4
 addi 4,4,16
 vperm 1,1,2,0
 lvx 4,0,4
 addi 4,4,16
 vperm 2,2,3,0
 lvx 5,0,4
 addi 4,4,15
 vperm 3,3,4,0
 lvx 6,0,4
 addi 4,11,64
 vperm 4,4,5,0
 stvx 1,0,4
 addi 4,4,16
 vperm 5,5,6,0
 stvx 2,0,4
 addi 4,4,16
 stvx 3,0,4
 addi 4,4,16
 stvx 4,0,4
 addi 4,4,16
 stvx 5,0,4
 b %(args)s''',hb=hb)
    if big: F('''%(big)s: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
 std 0,16(1)
 stdu 1,-192(1)
 std 3,112(1)
 std 4,120(1)
 std 5,128(1)
 std 6,136(1)
 std 7,144(1)
 std 8,152(1)
 std 9,160(1)
 std 11,168(1)
 lwz 3,4(3)
 bl a17b70
 ld 4,120(1)
 ld 5,112(1)
 std 3,176(1)
 lwz 5,4(5)
 bl a947fcc
 ld 12,176(1)
 ld 3,112(1)
 ld 4,120(1)
 ld 5,128(1)
 ld 6,136(1)
 ld 7,144(1)
 ld 8,152(1)
 ld 9,160(1)
 ld 11,168(1)
 addi 1,1,192
 ld 0,16(1)
 cmplw 7,3,3                # nothing to copy into the job (what stands there is not read)
 mtlr 0
%(cr)s b %(fill)s''',cr=' cmpw 0,0                   # the raising of the number of all jobs was checked before\n' if gx else '')
    if big and gx:                                  # the big way leaves the function between the stwcx. of e464d8 and the lwarx that follows: look at the result here
        i=[k for k,x in enumerate(o) if x.startswith(' bgt 6,')][0]
        o[i]=' bgt 6,'+L('bigc'); A('''%s: beq+ 0,%s
%s: lwarx 10,0,8a
'''%(L('bigc'),Z['big'],L('bg2'))); o.pop(); A('%s: beq+ 0,%s\n lis 9,0xe4\n addi 9,9,0x64d8\n%s: lwarx 10,0,9\n addi 10,10,1\n stwcx. 10,0,9\n bne- %s\n lwz 9,0(3)\n b %s'%(L('bigc'),Z['big'],L('bg2'),L('bg2'),Z['big']))
    A('%s: stdu 1,-304(1)\n b a61e3a4'%Z['old'])
    return '\n'.join(x for x in o if x)+'\n'
HEAD=''' .text
 .align 7
 .globl ja_378
 .globl ja_210
 .globl ja_514
 .globl ja_3a0
ja_378: mr 7,5
 li 6,0
 li 5,0
 b ja_3a0
ja_210: mr 7,6
 mr 6,5
 li 5,0
 b ja_3a0
ja_514: mr 7,6
 li 6,0
ja_3a0:
'''
def part(n='ja',**k): return HEAD+text(n,**k)
if __name__=='__main__':
    import sys; k=dict(x.split('=') for x in sys.argv[2:]); open(sys.argv[1],'w',newline='\n').write(part(**{a:int(b) for a,b in k.items()}))
