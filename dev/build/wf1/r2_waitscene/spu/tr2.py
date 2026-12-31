"""tr2.py = tr.py with switchable places: every brsl, hbrr and heqi and the word 4004 looks into OV[] first (a target there = the changed program).  SPE machine code -> C for the PC: tr2.py out.c file.bin@address(hex) ...   The generated run(pc) works on the local store LS[] and the registers R[]; counts cycles with a simple model of the two pipes"""
import sys, subprocess, re, os
OD = 'wsl'; out = sys.argv[1]; C = {}; MN = set()
def dis(path, base):
    p = path.replace('C:', '/mnt/c'); t = subprocess.run(['wsl', '-e', '/usr/local/ps3dev/spu/bin/spu-objdump', '-D', '-b', 'binary', '-m', 'spu', '-EB', '--adjust-vma=%#x' % base, '-M', 'no-aliases', p], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')).stdout
    for l in t.splitlines():
        m = re.match(r'\s*([0-9a-f]+):\t((?:[0-9a-f]{2} ){4})\t(\S+)\s*(.*)', l)
        if m: C[int(m[1], 16)] = (int(m[2].replace(' ', ''), 16), m[3], m[4].split('#')[0].split('<')[0].strip())
for a in sys.argv[2:]:
    f, b = a.split('@'); b, _, rg = b.partition(':'); old = dict(C); dis(f, int(b, 16))
    if rg:
        rg = [tuple(int(x, 16) + int(b, 16) for x in q.split('-')) for q in rg.split(',')]
        for k in [k for k in C if k not in old and not any(x <= k < y for x, y in rg)]: del C[k]
sx = lambda v, n: v - (1 << n) if v >> n - 1 & 1 else v
E = {}                                                     # mnemonic -> (C text, pipe 0 even 1 odd, latency)
def d(names, txt, pipe, lat):
    for n in names.split(): E[n] = (txt, pipe, lat)
W = lambda e: 'FW T.w[i]=%s; D=T;' % e
B = lambda e: 'FB SB(T,i,%s); D=T;' % e
H = lambda e: 'FH SH(T,i,%s); D=T;' % e
d('lqd lqx lqa lqr', 'D=ld(EA);', 1, 6); d('stqd stqx stqa stqr', 'st(EA,D);', 1, 6)
for n, s in (('cb', 1), ('ch', 2), ('cw', 4), ('cd', 8)): d('%sd %sx' % (n, n), 'D=ins(EAR,%d);' % s, 1, 4)
d('il', W('(u32)I'), 0, 2); d('ila', W('U'), 0, 2); d('ilh', W('(U<<16|U)'), 0, 2); d('ilhu', W('U<<16'), 0, 2); d('iohl', W('D.w[i]|U'), 0, 2); d('fsmbi', B('U>>(15-i)&1?255:0'), 1, 4)
d('a', W('A.w[i]+BB.w[i]'), 0, 2); d('ai', W('A.w[i]+(u32)I'), 0, 2); d('sf', W('BB.w[i]-A.w[i]'), 0, 2); d('sfi', W('(u32)I-A.w[i]'), 0, 2); d('ah', H('GH(A,i)+GH(BB,i)'), 0, 2); d('ahi', H('GH(A,i)+I'), 0, 2); d('sfh', H('GH(BB,i)-GH(A,i)'), 0, 2); d('sfhi', H('I-GH(A,i)'), 0, 2)
d('cg', W('((u64)A.w[i]+BB.w[i])>>32'), 0, 2); d('bg', W('BB.w[i]>=A.w[i]'), 0, 2); d('addx', W('A.w[i]+BB.w[i]+(D.w[i]&1)'), 0, 2); d('sfx', W('BB.w[i]-A.w[i]-1+(D.w[i]&1)'), 0, 2)
d('mpy', W('(int)(short)A.w[i]*(short)BB.w[i]'), 0, 7); d('mpyi', W('(int)(short)A.w[i]*I'), 0, 7); d('mpyu', W('(A.w[i]&0xffff)*(BB.w[i]&0xffff)'), 0, 7); d('mpyui', W('(A.w[i]&0xffff)*(I&0xffff)'), 0, 7); d('mpyh', W('((A.w[i]>>16)*(BB.w[i]&0xffff))<<16'), 0, 7); d('mpya', W('(int)(short)A.w[i]*(short)BB.w[i]+CC.w[i]'), 0, 7)
d('mpys', W('((int)(short)A.w[i]*(int)(short)BB.w[i])>>16'), 0, 7); d('clz', W('A.w[i]?__builtin_clz(A.w[i]):32'), 0, 2); d('xsbh', H('(signed char)GH(A,i)'), 0, 2); d('xshw', W('(int)(short)A.w[i]'), 0, 2); d('fsmb', 'x=A.w[0]; ' + B('x>>(15-i)&1?255:0'), 1, 4); d('fsmh', 'x=A.w[0]; ' + H('x>>(7-i)&1?65535:0'), 1, 4); d('fsm', 'x=A.w[0]; ' + W('x>>(3-i)&1?~0u:0'), 1, 4)
d('gb', 'x=0; FW x|=(A.w[i]&1)<<(3-i); T=Z; T.w[0]=x; D=T;', 1, 4); d('gbh', 'x=0; FH x|=(GH(A,i)&1)<<(7-i); T=Z; T.w[0]=x; D=T;', 1, 4); d('gbb', 'x=0; FB x|=(GB(A,i)&1)<<(15-i); T=Z; T.w[0]=x; D=T;', 1, 4)
for n, e in (('and', '%s&%s'), ('or', '%s|%s'), ('xor', '%s^%s')): d(n, W(e % ('A.w[i]', 'BB.w[i]')), 0, 2); d(n + 'i', W(e % ('A.w[i]', '(u32)I')), 0, 2); d(n + 'hi', H(e % ('GH(A,i)', 'I')), 0, 2); d(n + 'bi', B(e % ('GB(A,i)', '(I&255)')), 0, 2)
d('andc', W('A.w[i]&~BB.w[i]'), 0, 2); d('orc', W('A.w[i]|~BB.w[i]'), 0, 2); d('nand', W('~(A.w[i]&BB.w[i])'), 0, 2); d('nor', W('~(A.w[i]|BB.w[i])'), 0, 2); d('eqv', W('~(A.w[i]^BB.w[i])'), 0, 2); d('orx', 'x=A.w[0]|A.w[1]|A.w[2]|A.w[3]; T=Z; T.w[0]=x; D=T;', 1, 4)
d('selb', W('(CC.w[i]&BB.w[i])|(~CC.w[i]&A.w[i])'), 0, 2); d('shufb', 'D=shuf(A,BB,CC);', 1, 4)
d('shl', W('(BB.w[i]&63)>31?0:A.w[i]<<(BB.w[i]&63)'), 0, 4); d('shli', W('(I&63)>31?0:A.w[i]<<(I&63)'), 0, 4); d('shlh', H('(GH(BB,i)&31)>15?0:GH(A,i)<<(GH(BB,i)&31)'), 0, 4); d('shlhi', H('(I&31)>15?0:GH(A,i)<<(I&31)'), 0, 4)
d('rot', W('rl(A.w[i],BB.w[i]&31)'), 0, 4); d('roti', W('rl(A.w[i],I&31)'), 0, 4); d('roth', H('GH(A,i)<<(GH(BB,i)&15)|GH(A,i)>>((16-GH(BB,i))&15)'), 0, 4); d('rothi', H('GH(A,i)<<(I&15)|GH(A,i)>>((16-I)&15)'), 0, 4)
d('rotm', W('(-BB.w[i]&63)>31?0:A.w[i]>>(-BB.w[i]&63)'), 0, 4); d('rotmi', W('(-I&63)>31?0:A.w[i]>>(-I&63)'), 0, 4); d('rotma', W('(int)A.w[i]>>((-BB.w[i]&63)>31?31:(-BB.w[i]&63))'), 0, 4); d('rotmai', W('(int)A.w[i]>>((-I&63)>31?31:(-I&63))'), 0, 4); d('rothmi', H('(-I&31)>15?0:GH(A,i)>>(-I&31)'), 0, 4); d('rothm', H('(-GH(BB,i)&31)>15?0:GH(A,i)>>(-GH(BB,i)&31)'), 0, 4); d('rotmahi', H('(short)GH(A,i)>>((-I&31)>15?15:(-I&31))'), 0, 4)
for n, k, u in (('', 'BB.w[0]', ''), ('i', '(u32)I', '')): d('shlqby' + n, 'x=%s&31; ' % k + B('i+x<16?GB(A,i+x):0'), 1, 4); d('rotqby' + n, 'x=%s&15; ' % k + B('GB(A,(i+x)&15)'), 1, 4); d('rotqmby' + n, 'x=-%s&31; ' % k + B('i>=(int)x?GB(A,i-x):0'), 1, 4); d('shlqbi' + n, 'x=%s&7; ' % k + W('x?A.w[i]<<x|(i<3?A.w[i+1]>>(32-x):0):A.w[i]'), 1, 4); d('rotqbi' + n, 'x=%s&7; ' % k + W('x?A.w[i]<<x|A.w[(i+1)&3]>>(32-x):A.w[i]'), 1, 4); d('rotqmbi' + n, 'x=-%s&7; ' % k + W('x?A.w[i]>>x|(i?A.w[i-1]<<(32-x):0):A.w[i]'), 1, 4)
d('shlqbybi', 'x=BB.w[0]>>3&31; ' + B('i+x<16?GB(A,i+x):0'), 1, 4); d('rotqbybi', 'x=BB.w[0]>>3&15; ' + B('GB(A,(i+x)&15)'), 1, 4); d('rotqmbybi', 'x=-(BB.w[0]>>3)&31; ' + B('i>=(int)x?GB(A,i-x):0'), 1, 4)
for n, op in (('ceq', '=='), ('cgt', '>'), ('clgt', '>')):
    s = '(int)' if n == 'cgt' else ''; sh = '(short)' if n == 'cgt' else ''; sb = '(signed char)' if n == 'cgt' else ''
    d(n, W('%sA.w[i]%s%sBB.w[i]?~0u:0' % (s, op, s)), 0, 2); d(n + 'i', W('%sA.w[i]%s%sI?~0u:0' % (s, op, '(u32)' if n != 'cgt' else '')), 0, 2); d(n + 'h', H('%sGH(A,i)%s%sGH(BB,i)?65535:0' % (sh, op, sh)), 0, 2); d(n + 'hi', H('%sGH(A,i)%s%s(I)?65535:0' % (sh, op, '(u16)' if n != 'cgt' else '')), 0, 2); d(n + 'b', B('%sGB(A,i)%s%sGB(BB,i)?255:0' % (sb, op, sb)), 0, 2); d(n + 'bi', B('%sGB(A,i)%s%s(I)?255:0' % (sb, op, '(u8)' if n != 'cgt' else '(signed char)')), 0, 2)
F = lambda e: 'FW T.w[i]=fb(%s); D=T;' % e
d('fa', F('gf(A,i)+gf(BB,i)'), 0, 6); d('fs', F('gf(A,i)-gf(BB,i)'), 0, 6); d('fm', F('gf(A,i)*gf(BB,i)'), 0, 6); d('fma', F('(double)gf(A,i)*gf(BB,i)+gf(CC,i)'), 0, 6); d('fnms', F('gf(CC,i)-(double)gf(A,i)*gf(BB,i)'), 0, 6); d('fms', F('(double)gf(A,i)*gf(BB,i)-gf(CC,i)'), 0, 6)
d('frest', 'FW T.w[i]=gf(A,i)?est(1./gf(A,i),A.w[i]):0; D=T;', 1, 4); d('frsqest', 'FW T.w[i]=gf(A,i)?est(1./sqrt(fabs(gf(A,i))),A.w[i]):0; D=T;', 1, 4); d('fi', W('BB.w[i]'), 0, 7)
d('fcgt', W('gf(A,i)>gf(BB,i)?~0u:0'), 0, 2); d('fceq', W('gf(A,i)==gf(BB,i)?~0u:0'), 0, 2); d('fcmgt', W('fabsf(gf(A,i))>fabsf(gf(BB,i))?~0u:0'), 0, 2); d('fcmeq', W('fabsf(gf(A,i))==fabsf(gf(BB,i))?~0u:0'), 0, 2)
d('csflt', 'FW T.w[i]=fb((int)A.w[i]*ldexpf(1,-(I))); D=T;', 0, 7); d('cuflt', 'FW T.w[i]=fb(A.w[i]*ldexpf(1,-(I))); D=T;', 0, 7); d('cflts', 'FW { float q=gf(A,i)*ldexpf(1,I); T.w[i]=q>=2147483648.f?0x7fffffff:q<-2147483648.f?0x80000000u:(u32)(int)q; } D=T;', 0, 7); d('cfltu', 'FW { float q=gf(A,i)*ldexpf(1,I); T.w[i]=q>=4294967296.f?~0u:q<0?0:(u32)q; } D=T;', 0, 7)
d('mpyhhu', W('(A.w[i]>>16)*(BB.w[i]>>16)'), 0, 7); d('mpyhh', W('(int)(short)(A.w[i]>>16)*(short)(BB.w[i]>>16)'), 0, 7); d('cntb', B('__builtin_popcount(GB(A,i))'), 0, 4); d('sumb', 'FW { u32 p=0,q=0; int j; for(j=0;j<4;j++) p+=GB(A,4*i+j), q+=GB(BB,4*i+j); T.w[i]=q<<16|p; } D=T;', 0, 4); d('xswd', 'FW T.w[i]=(i&1)?A.w[i]:((int)A.w[i+1]<0?~0u:0); D=T;', 0, 2)
RI7 = set('cbd chd cwd cdd shlhi shli shlqbii shlqbyi rothi roti rotqbyi rotqbii rothmi rotmi rotqmbyi rotqmbii rotmahi rotmai'.split()); RRR = set('mpya selb shufb fma fnms fms'.split()); TA = set('csflt cuflt cflts cfltu'.split())
RI16 = set('il ilh ilhu iohl fsmbi lqa lqr stqa stqr'.split()); ONE = set('cntb xswd clz xsbh xshw fsmb fsmh fsm gb gbh gbb orx frest frsqest'.split()); STO = set('stqd stqx stqa stqr'.split())
def tr(a):
    w, mn, ops = C[a]; MN.add(mn); rt, ra, rb = w & 127, w >> 7 & 127, w >> 14 & 127; nx = a + 4; i16 = sx(w >> 7 & 0xffff, 16); src = []; dst = None; pipe, lat, txt = 0, 1, None
    if mn in ('nop', 'sync', 'dsync', 'syncc'): return ';', 0, 1, [], None
    if mn in ('hbrr', 'hbra'):
        q = re.findall(r'(?:0x)?([0-9a-f]+)', ops); return ('{ u32 o=OV[%#x]; HINT(%#x,o?o:%#x); }' % ((int(q[0], 16) & 0x3ffff) >> 2, int(q[0], 16) & 0x3ffff, int(q[1], 16) & 0x3ffff) if len(q) == 2 else ';'), 1, 1, [], None
    if mn == 'hbr':
        q = re.match(r'(?:0x)?([0-9a-f]+),\$(\d+)', ops); return ('HINT(%#x,R[%d].w[0]&0x3fffc);' % (int(q[1], 16) & 0x3ffff, int(q[2])) if q else ';'), 1, 1, [], None
    if mn in ('lnop', 'hbrp'): return ';', 1, 1, [], None
    J = lambda t: 'BR(%#x,%#x);' % (a, t & 0x3ffff); rel = a + 4 * i16; ab = 4 * (w >> 7 & 0xffff)
    if mn in ('br', 'bra'): return J(rel if mn == 'br' else ab), 1, 4, [], None
    if mn in ('brsl', 'brasl'): return '{ u32 o=OV[%#x]; T=Z; T.w[0]=%#x; R[%d]=T; BR(%#x,o?o:%#x); }' % (a >> 2, nx, rt, a, (rel if mn == 'brsl' else ab) & 0x3ffff), 1, 4, [], rt
    if a == 0x4004: return '{ u32 o=OV[%#x]; if (o) { T=Z; T.w[0]=%#x; R[79]=T; BR(%#x,o); } }' % (a >> 2, nx, a), 1, 4, [], None
    c = {'brnz': '%s.w[0]', 'brz': '!%s.w[0]', 'brhnz': '(%s.w[0]&0xffff)', 'brhz': '!(%s.w[0]&0xffff)'}
    if mn in c: return 'if(%s) %s' % (c[mn] % ('R[%d]' % rt), J(rel)), 1, 4, [rt], None
    c = {'binz': '%s.w[0]', 'biz': '!%s.w[0]', 'bihnz': '(%s.w[0]&0xffff)', 'bihz': '!(%s.w[0]&0xffff)'}
    if mn in c: return 'if(%s) BR(%#x,R[%d].w[0]&0x3fffc);' % (c[mn] % ('R[%d]' % rt), a, ra), 1, 4, [rt, ra], None
    if mn == 'bi': return 'BR(%#x,R[%d].w[0]&0x3fffc);' % (a, ra), 1, 4, [ra], None
    if mn == 'bisl': return 'x=R[%d].w[0]; T=Z; T.w[0]=%#x; R[%d]=T; BR(%#x,x&0x3fffc);' % (ra, nx, rt, a), 1, 4, [ra], rt
    if mn == 'wrch': return 'wrch(%d,R[%d]);' % (ra, rt), 1, 6, [rt], None
    if mn in ('rdch', 'rchcnt'): return 'R[%d]=%s(%d);' % (rt, mn, ra), 1, 6, [], rt
    if mn in ('stop', 'stopd'): return 'STOP(%#x);' % a, 1, 4, [], None
    if mn in ('heqi', 'heq', 'hgt', 'hgti', 'hlgt', 'hlgti'):
        I = sx(w >> 14 & 1023, 10); return ('{ u32 o=OV[%#x]; if (o) { T=Z; T.w[0]=%#x; R[2]=T; BR(%#x,o); } } if(R[%d].w[0]==(u32)%d) STOP(%#x);' % (a >> 2, nx, a, ra, I, a) if mn == 'heqi' else 'STOP(%#x);' % a), 0, 2, [ra], None
    if mn not in E: return 'BAD(%#x,"%s");' % (a, mn), 0, 1, [], None
    txt, pipe, lat = E[mn]; I = U = 0; T = rt
    if mn in RRR: T = w >> 21 & 127; src = [ra, rb, rt]; txt = txt.replace('CC', 'R[%d]' % rt)
    elif mn in RI16: I = i16; U = w >> 7 & 0xffff; src = [rt] if mn in ('iohl', 'stqa', 'stqr') else []; txt = txt.replace('EA', '%#x' % ((ab if mn in ('lqa', 'stqa') else rel) & 0x3fff0))
    elif mn == 'ila': U = w >> 7 & 0x3ffff
    elif mn in RI7: I = sx(w >> 14 & 127, 7); src = [ra]; txt = txt.replace('EAR', '(R[%d].w[0]+%d)' % (ra, I))
    elif mn in TA: I = (173 if mn in ('cflts', 'cfltu') else 155) - (w >> 14 & 255); src = [ra]
    elif mn in ONE: src = [ra]
    elif mn[-1:] == 'i' and mn != 'fi' and mn[-4:] != 'bybi' or mn in ('lqd', 'stqd'): I = sx(w >> 14 & 1023, 10); src = [ra]
    else: src = [ra, rb]
    if mn in ('lqd', 'stqd'): txt = txt.replace('EA', '((R[%d].w[0]+%d)&0x3fff0)' % (ra, 16 * I))
    if mn in ('lqx', 'stqx'): txt = txt.replace('EA', '((R[%d].w[0]+R[%d].w[0])&0x3fff0)' % (ra, rb))
    if mn in ('cbx', 'chx', 'cwx', 'cdx'): txt = txt.replace('EAR', '(R[%d].w[0]+R[%d].w[0])' % (ra, rb))
    if mn in STO or mn in ('addx', 'sfx'): src = src + [rt]
    txt = re.sub(r'\bBB\b', 'R[%d]' % rb, txt); txt = re.sub(r'\bA\b', 'R[%d]' % ra, txt); txt = re.sub(r'\bD\b', 'R[%d]' % T, txt); txt = re.sub(r'\bI\b', '(%d)' % I, txt); txt = re.sub(r'\bU\b', '%#xu' % U, txt)
    return txt, pipe, lat, src, None if mn in STO else T
CH = 0x1000
with open(out, 'w', newline='\n') as g:
    g.write('#include "spusim.h"\nextern u32 OV[0x10000];\n'); K = sorted({a // CH for a in C})
    for k in K:
        g.write('static int run_%x(u32 *pp) { u32 pc = *pp; Q T; const Q Z={{0}}; u32 x; int i; (void)x; (void)i; (void)Z; top: switch(pc) {\n' % k); last = 0
        for a in sorted(a for a in C if a // CH == k):
            txt, pipe, lat, src, dst = tr(a); g.write('case %#x: ISSUE(%#x,%d,%d,%s,%s) %s\n' % (a, a, pipe, lat, ','.join(str(x) for x in (src + [-1] * 3)[:3]), -1 if dst is None else dst, txt)); last = a
        g.write('*pp = %#x; return 2;\ndefault: *pp = pc; return 2; } }\n' % (last + 4))
    g.write('static int (*const F[64])(u32 *) = { %s };\n' % ', '.join('[%d] = run_%x' % (k, k) for k in K))
    g.write('int run(u32 *pp) { u32 k = *pp >> 12; return k < 64 && F[k] ? F[k](pp) : -1; }\n')
print(len(C), 'Befehle,', len(MN), 'Arten; nicht nachgebaut:', sorted(m for m in MN if m not in E and m not in 'nop sync syncc dsync lnop hbrr hbra hbr hbrp br bra brsl brasl brnz brz brhnz brhz binz biz bihnz bihz bi bisl wrch rdch rchcnt stop stopd heqi'.split()))
