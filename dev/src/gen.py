"""Builds a debug EBOOT ELF: loader for the plugin and, optionally, timed call sites.
usage: gen.py in.elf out.elf cfg.json [--timers]"""
import sys, os, struct, json, subprocess
from elfppc import Elf
H = os.path.dirname(os.path.abspath(__file__)); BIN = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-'
inp, out, cfgp = sys.argv[1:4]; timers = '--timers' in sys.argv
e = Elf(inp); C = json.load(open(cfgp)); C = {k: (int(v, 16) if isinstance(v, str) and v.startswith('0x') else v) for k, v in C.items()}
if timers:
    if C.get('sites') in ('bo3', 'bo3zm', 'bo3zmd', 'bo3zms', 'bo3zma'):
        import sites as S; G = S.MP if C['sites'] == 'bo3' else S.ZM; coll, why = S.server(e, G, C.get('budget', 640)) if C['sites'] == 'bo3zms' else S.server(e, G, C.get('budget', 640), 8, 24, [int(x, 16) for x in C['roots']], True) if C['sites'] == 'bo3zma' else S.detail(e, G, C.get('budget', 640)) if C['sites'] == 'bo3zmd' else S.collect(e, G); names = G['N']
    else:                                                      # own list: "address:thread", names by called function
        coll = {int(k.split(':')[0], 16): (e.target(int(k.split(':')[0], 16)), (k.split(':') + ['M'])[1]) for k in C['sites']}; names = {int(k, 16): v for k, v in C['names'].items()}
else: coll, names = {}, {}
GPU = [(int(a, 16), n) for a, n in C.get('gpu', [])]          # drawing steps that get time stamps of the graphics chip
for a in [int(q[0], 16) for q in C.get('gpu', []) + C.get('switch', [])]: coll.pop(a, None)
lst = sorted(coll.items())
p0, p1 = e.ph[0], e.ph[1]
end0 = p0[3] + p0[5]; CAVE = (end0 + 0x7f) & ~0x7f; LIM0 = (end0 + 0xffff) & ~0xffff
assert LIM0 <= p1[3] and p0[2] + (LIM0 - p0[3]) <= p1[2], 'no room behind the code segment'
end1 = p1[3] + p1[6]; RECS = (end1 + 0x3f) & ~0x3f; LIM1 = (end1 + 0xffff) & ~0xffff
HK = C.get('hooks', {}); SW = RECS + 64*len(lst); CB = {k: int(v, 16) for k, v in C.get('cb', {}).items()}; CBW = SW + (64 if HK else 0); SWT = CBW + (64 if CB else 0); SWI = [(int(q[0], 16), q[1], q[2]) for q in C.get('switch', [])]; RECEND = SWT + (8*len(SWI) + 63 & ~63)   # switch words, then counters
assert RECEND <= LIM1, 'no room for %d records' % len(lst)
idx = lambda a: next((i for i, (c, _) in enumerate(lst) if c == a), 0xffffffff)
hi = lambda x: x >> 16 & 0xffff; lo = lambda x: x & 0xffff
L = []; w = L.append
w('.machine ppc64\n.text\n.globl _start\n_start:')
# ---- loader, called instead of main ----
w(f'''hook_main:
 mflr 0
 std 0,16(1)
 stdu 1,-0x100(1)
 std 3,0x70(1); std 4,0x78(1); std 5,0x80(1); std 6,0x88(1); std 2,0x28(1)
 li 0,1; std 0,0xd8(1); li 0,0; std 0,0xe8(1)
 lis 3,s_path@h; ori 3,3,s_path@l; li 4,0; li 5,0; li 11,480; sc
 std 3,0xe0(1); cmpwi 3,0; bge loaded
 lis 3,s_path2@h; ori 3,3,s_path2@l; li 4,0; li 5,0; li 11,480; sc
 std 3,0xe8(1); cmpwi 3,0; blt fail
loaded:
 std 3,0x90(1)
 li 0,0x28; std 0,0xa0(1); li 0,1; std 0,0xa8(1); li 0,-1; std 0,0xb0(1); std 0,0xc0(1); li 0,0; std 0,0xb8(1)
 li 4,0; addi 5,1,0xa0; li 11,481; sc
 li 0,2; std 0,0xd8(1); std 3,0xe0(1); cmpwi 3,0; bne fail
 ld 11,0xb0(1); cmpdi 11,-1; beq fail
 clrldi 11,11,32
 lwz 0,0(11); lwz 2,4(11); mtctr 0
 li 3,4; lis 4,cfg@h; ori 4,4,cfg@l; bctrl
 ld 2,0x28(1)
 extsw 3,3; std 3,0xb8(1); li 0,2; std 0,0xa8(1)
 ld 3,0x90(1); li 4,0; addi 5,1,0xa0; li 11,481; sc
 lis 4,s_ok@h; ori 4,4,s_ok@l; li 5,{len(C['okmsg'])}; b say
fail:
 lis 3,s_err@h; ori 3,3,s_err@l; li 4,577; addi 5,1,0xf0; li 6,438; li 7,0; li 8,0; li 11,801; sc
 cmpwi 3,0; bne 9f
 lwa 3,0xf0(1); addi 4,1,0xd8; li 5,24; addi 6,1,0xd0; li 11,803; sc
 lwa 3,0xf0(1); li 11,804; sc
9: lis 4,s_no@h; ori 4,4,s_no@l; li 5,{len(C['nomsg'])}
say: li 3,0; addi 6,1,0xd0; li 11,403; sc
 ld 3,0x70(1); ld 4,0x78(1); ld 5,0x80(1); ld 6,0x88(1); ld 2,0x28(1)
 addi 1,1,0x100
 ld 0,16(1); mtlr 0
 b main_fn''')
# ---- timer stubs ----
w('''
 .align 4
enter:
 mtctr 12
1: lwarx 12,0,11
 cmpwi 7,12,0
 bne 7,2f
 stwcx. 13,0,11
 bne- 1b
 b 3f
2: cmplw 7,12,13
 bnectr 7
 lwz 12,8(11)
 cmplw 7,1,12
 bltctr 7
3: mflr 0
 stw 0,4(11)
 stw 1,8(11)''')
base = RECS
w(f''' lis 12,{hi(base)}
 ori 12,12,{lo(base)}
 subf 12,12,11
 srwi 12,12,2
 addis 12,12,exits@ha
 addi 12,12,exits@l
 mtlr 12
4: mftb 0
 cmpwi 7,0,0
 beq- 7,4b
 std 0,40(11)
 bctr
 .align 4
leave:
 mftb 0
 cmpwi 7,0,0
 beq- 7,leave
 ld 12,40(11)
 subf 0,12,0
 ld 12,24(11)
 add 12,12,0
 std 12,24(11)
 ld 12,32(11)
 cmpld 7,0,12
 ble 7,6f
 std 0,32(11)
6: lwz 12,20(11)
 addi 12,12,1
 stw 12,20(11)
 lwz 0,4(11)
 mtlr 0
 li 12,0
 stw 12,0(11)
 blr
 .align 4
entries:''')
for i, (c, (t, tag)) in enumerate(lst):
    r = RECS + 64*i
    n = next((k for k, v in CB.items() if v == c), None)
    tt = f'lis 12,cb_{n}@h; ori 12,12,cb_{n}@l' if n else f'lis 12,{hi(t)}; ori 12,12,{lo(t)}' if t else 'mfctr 12; nop'      # t = 0: call through a pointer
    w(f' lis 11,{hi(r)}; ori 11,11,{lo(r)}; {tt}; b enter; nop')
w(' .align 4\nexits:')
for i in range(len(lst)):
    r = RECS + 64*i; w(f' lis 11,{hi(r)}; ori 11,11,{lo(r)}; b leave; nop')
# ---- patches that the plugin switches on and off; all switch words are 0 (= original behaviour) until then ----
if HK:
    w(f''' .align 4
stub_wait:
 lis 12,{hi(SW)}; ori 12,12,{lo(SW)}
 lwz 9,8(12); addi 9,9,1; stw 9,8(12)
 lwz 10,0(12)
 ld 3,0(29)
 cmpld 7,3,31
 bgt 7,1f
 lwz 9,12(12); addi 9,9,1; stw 9,12(12)
 cmpwi 7,10,0
 beq 7,3f
 b ret_wait
1: cmpwi 7,10,0
 beq 7,3f
 mftb 8
2: or 31,31,31
 or 31,31,31
 ld 3,0(29)
 cmpld 7,3,31
 ble 7,4f
 mftb 9
 subf 9,8,9
 cmpld 7,9,10
 ble 7,2b
3: lwz 9,20(12); addi 9,9,1; stw 9,20(12)
 li 11,141; li 3,50; sc
 b ret_wait
4: lwz 9,16(12); addi 9,9,1; stw 9,16(12)
 b ret_wait
stub_sleep:
 lis 12,{hi(SW)}; ori 12,12,{lo(SW)}
 lwz 9,24(12); addi 9,9,1; stw 9,24(12)
 li 3,1000
 lwz 10,4(12)
 cmpwi 7,10,0
 beq 7,5f
 mr 3,10
5: b ret_sleep
stub_end:''')
# ---- places where the plugin may take part: the words at CBW hold descriptors of its functions, 0 = not used ----
if CB:
    for i, k in enumerate(('pad', 'info')):       # original first, then plugin(r3, r4, result)
        w(f''' .align 4
cb_{k}:
 std 2,40(1); mflr 0; std 0,16(1); stdu 1,-0x90(1)
 std 3,0x70(1); std 4,0x78(1); std 2,0x28(1)
 bl tgt_{k}
 ld 2,0x28(1)
 lis 12,{hi(CBW)}; ori 12,12,{lo(CBW)}; lwz 12,{4*i}(12); cmpwi 12,0; beq 1f
 mr 5,3; ld 3,0x70(1); ld 4,0x78(1)
 lwz 0,0(12); lwz 2,4(12); mtctr 0; bctrl
 extsw 3,3; ld 2,0x28(1)
1: addi 1,1,0x90; ld 0,16(1); mtlr 0; blr''')
    for i, k in enumerate(('main', 'srv')):       # plugin first, then on to the original function
        w(f''' .align 4
cb_{k}:
 mflr 0; std 0,16(1); stdu 1,-0xa0(1)
 std 3,0x70(1); std 4,0x78(1); std 5,0x80(1); std 6,0x88(1); std 2,0x28(1)
 lis 12,{hi(CBW)}; ori 12,12,{lo(CBW)}; lwz 12,{8+4*i}(12); cmpwi 12,0; beq 1f
 lwz 0,0(12); lwz 2,4(12); mtctr 0; bctrl
 ld 2,0x28(1)
1: ld 3,0x70(1); ld 4,0x78(1); ld 5,0x80(1); ld 6,0x88(1)
 addi 1,1,0xa0; ld 0,16(1); mtlr 0
 b tgt_{k}''')
    w('cb_end: nop')
if GPU:                                              # keeps all argument registers, asks the plugin before and after the original call
    w(f''' .align 4
gpu_e: lis 12,{hi(CBW)}; ori 12,12,{lo(CBW)}; lwz 12,20(12); b 1f
gpu_b: lis 12,{hi(CBW)}; ori 12,12,{lo(CBW)}; lwz 12,16(12)
1: cmpwi 12,0; bne 2f; li 3,0; blr                       # no plugin: never skip
2: mflr 0; std 0,16(1); stdu 1,-0x80(1)
 lwz 0,0(12); lwz 2,4(12); mtctr 0; bctrl
 addi 1,1,0x80; ld 0,16(1); mtlr 0; blr''')
    for i, (a, _) in enumerate(GPU):
        w(f' .align 4\ngpu_{i}: mflr 0; std 0,16(1); stdu 1,-0x140(1); std 2,0x28(1)')
        w(''.join(f' std {k},{0x70 + 8*(k-3):#x}(1);' for k in range(3, 11)) + ''.join(f' stfd {k},{0xb0 + 8*(k-1):#x}(1);' for k in range(1, 14)))
        w(f' li 3,{i}; bl gpu_b; ld 2,0x28(1); cmpwi 3,0')      # result not 0 = leave this step out (tests only)
        w(''.join(f' ld {k},{0x70 + 8*(k-3):#x}(1);' for k in range(3, 11)) + ''.join(f' lfd {k},{0xb0 + 8*(k-1):#x}(1);' for k in range(1, 14)))
        w(f' beq 1f; li 3,0; b 2f\n1: bl gtgt_{i}\n2: std 3,0x70(1); stfd 1,0xb0(1); li 3,{i}; bl gpu_e; ld 2,0x28(1)\n ld 3,0x70(1); lfd 1,0xb0(1); addi 1,1,0x140; ld 0,16(1); mtlr 0; blr')
    w('gpu_end: nop')
# ---- switches for tests in a running match: 'li' = other constant (word is added to it), 'skip' = call only every n-th time (0 = always, ffffffff = never) ----
for k, (a, kind, _) in enumerate(SWI):
    W = SWT + 8*k; x = e.u(a)
    if kind == 'li':
        X = x >> 21 & 31; assert x >> 26 == 14 and not x >> 16 & 31 and X, hex(a); im = (x & 0xffff ^ 0x8000) - 0x8000; h = W + 0x8000 >> 16; l = W - (h << 16)
        w(f' .align 4\nsw_{k}: lis {X},{h}; lwa {X},{l}({X}); addi {X},{X},{im}; b swret_{k}')
    else:
        assert kind == 'skip' and x >> 26 == 18 and x & 3 == 1, hex(a)
        w(f' .align 4\nsw_{k}: lis 12,{hi(W)}; ori 12,12,{lo(W)}; lwz 11,0(12); cmpwi 7,11,0; bne 7,1f; b swret_{k}\n1: lwz 11,4(12); addi 11,11,1; lwz 0,0(12); cmplw 7,11,0; blt 7,2f; li 11,0; stw 11,4(12); b swret_{k}\n2: stw 11,4(12); li 3,0; blr')
if SWI: w('sw_end: nop')
# ---- data ----
w(' .align 4\ncfg:')
for v in ('0x54425034' if GPU else '0x54425033' if CB else '0x54425032' if HK else '0x54425031', len(lst), RECS, 'table', C['modlist'], C['pool'], C['workers'], C['nworkers'], C['threads'], C['ctrlslot'], C['maxfps'], C['vsync'],
          idx(C['site_swap']), idx(C['site_main']), idx(C['site_server']), 's_log1', 's_log2', SW if HK else 0, CBW if CB else 0, *((len(GPU), 'gtable') if GPU else ())): w(f' .long {v}')
if GPU:
    w('gtable:')
    for i, (a, _) in enumerate(GPU): w(f' .long {a:#x},gn_{i}')
w('table:')
tags = {'M': 0, 'R': 1, 'S': 2, 'W': 3}
for i, (c, (t, tag)) in enumerate(lst): w(f' .long {c:#x},{t:#x},{tags[tag]},n_{t:x}')
for i, (_, n) in enumerate(GPU): w(f'gn_{i}: .asciz {json.dumps(n)}')
for t in sorted({v[0] for _, v in lst}): w(f'n_{t:x}: .asciz "{names.get(t, "")}"')
for n, k in (('s_path', 'plugin'), ('s_path2', 'plugin2'), ('s_err', 'errfile'), ('s_log1', 'log1'), ('s_log2', 'log2'), ('s_ok', 'okmsg'), ('s_no', 'nomsg')): w(f'{n}: .asciz {json.dumps(C[k])}')
b = os.path.join(H, '../build', os.path.splitext(os.path.basename(out))[0])
open(b + '.S', 'w', newline='\n').write('\n'.join(L) + '\n')
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: sys.exit(' '.join(a) + '\n' + r.stdout[:3000] + r.stderr[:3000])
    return r.stdout
run(BIN + 'as.exe', '-a64', '-o', b + '.o', b + '.S')
run(BIN + 'ld.exe', '-m', 'elf64_lv2', '-nostdlib', '--defsym', 'main_fn=' + hex(C['main']), *[x for k, v in CB.items() for x in ('--defsym', 'tgt_%s=%#x' % (k, e.target(v)))], *[x for i, (a, _) in enumerate(GPU) for x in ('--defsym', 'gtgt_%d=%#x' % (i, e.target(a)))], *[x for k, (a, kd, _) in enumerate(SWI) for x in ('--defsym', 'swret_%d=%#x' % (k, a + 4 if kd == 'li' else e.target(a)))], *[x for k, h in HK.items() for x in ('--defsym', 'ret_%s=%s' % (k, h['ret']))], '-Ttext', hex(CAVE), '-e', '_start', '-o', b + '.cave.elf', b + '.o')
run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.text', b + '.cave.elf', b + '.bin')
sym = {l.split()[2]: int(l.split()[0], 16) for l in run(BIN + 'nm.exe', b + '.cave.elf').splitlines() if len(l.split()) == 3}
cave = open(b + '.bin', 'rb').read(); assert sym['_start'] == CAVE and CAVE + len(cave) <= LIM0, 'cave too big'
f = bytearray(e.f); off = lambda a: a - p0[3] + p0[2]
assert not any(f[off(end0):off(CAVE) + len(cave)]), 'space not empty'
f[off(CAVE):off(CAVE) + len(cave)] = cave
def bl(src, dst, link=1):
    d = dst - src; assert -0x2000000 <= d < 0x2000000; struct.pack_into('>I', f, off(src), 0x48000000 | d & 0x3fffffc | link)
for pa, old, new in C.get('patches', []):                      # [address, old word, new word]
    pa, old, new = (int(v, 16) for v in (pa, old, new)); assert struct.unpack_from('>I', f, off(pa))[0] == old; struct.pack_into('>I', f, off(pa), new)
assert e.target(C['maincall']) == C['main']; bl(C['maincall'], CAVE)
for k, h in HK.items():
    a, old = int(h['at'], 16), int(h['old'], 16); assert struct.unpack_from('>I', f, off(a))[0] == old and a not in coll, hex(a); bl(a, sym['stub_' + k], 0)
for k, v in CB.items():
    if v not in coll: bl(v, sym['cb_' + k])
for i, (c, _) in enumerate(lst): bl(c, sym['entries'] + 24*i)
for i, (a, _) in enumerate(GPU): bl(a, sym['gpu_%d' % i])
for k, (a, kd, _) in enumerate(SWI):
    if kd == 'skip': bl(a, sym['sw_%d' % k])
    else: bl(a, sym['sw_%d' % k], 0)
new0 = CAVE + len(cave) - p0[3]
struct.pack_into('>QQ', f, e.phoff + 32, new0, new0)
if lst or HK or CB or SWI: struct.pack_into('>Q', f, e.phoff + 56 + 40, RECEND - p1[3])
open(out, 'wb').write(f)
json.dump({'cave': CAVE, 'len': len(cave), 'recs': RECS, 'sites': len(lst), 'sym': {k: sym[k] for k in ('hook_main', 'enter', 'leave', 'entries', 'exits', 'cfg', 'table', 'stub_wait', 'stub_sleep', 'stub_end', 'cb_pad', 'cb_info', 'cb_main', 'cb_srv', 'cb_end', 'gpu_b', 'gpu_e', 'gpu_end', *('gpu_%d' % i for i in range(len(GPU))), *('sw_%d' % k for k in range(len(SWI))), 'sw_end') if k in sym}, 'sw': SW if HK else 0, 'cbw': CBW if CB else 0, 'switches': {n: hex(SWT + 8*k) for k, (_, _, n) in enumerate(SWI)}, 'gpu': [n for _, n in GPU]}, open(b + '.json', 'w'))
print(f'{os.path.basename(out)}: {len(lst)} timed calls, cave {CAVE:#x}+{len(cave):#x} (limit {LIM0:#x}), records {RECS:#x}..{RECEND:#x} (limit {LIM1:#x})')
