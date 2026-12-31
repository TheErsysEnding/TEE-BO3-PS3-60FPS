"""asm.py: very small assembler for glue code.  asm(text, at, sym) -> words; "name:" labels, registers rN, numbers hex with 0x or names of sym; @hi/@lo for ilhu/iohl"""
import re
from spuisa import enc, dec, OPC
def asm(src, at, sym=None, only=False):
    sym = dict(sym or {}); L = []; pc = at
    for l in src.split('\n'):
        l = l.split(';')[0].strip()
        while True:
            m = re.match(r'(\w+):\s*', l)
            if not m: break
            sym[m.group(1)] = pc; l = l[m.end():]
        if l: L.append((pc, l)); pc += 4
    if only: return sym
    def val(x):
        x = x.strip(); h = None
        if x.endswith('@hi'): h = 'h'; x = x[:-3]
        elif x.endswith('@lo'): h = 'l'; x = x[:-3]
        v = sum((1 if s != '-' else -1) * (sym[t] if t in sym else int(t, 0)) for s, t in re.findall(r'([+-]?)\s*(\w+)', x))
        return v >> 16 & 0xffff if h == 'h' else v & 0xffff if h == 'l' else v
    W = []
    for pc, l in L:
        op, _, r = l.partition(' '); a = [x.strip() for x in r.split(',')] if r.strip() else []; reg = lambda x: int(re.fullmatch(r'r(\d+)', x).group(1))
        if op == '.long': W.append(val(a[0]) & 0xffffffff); continue
        if op in ('lqd', 'stqd', 'cwd', 'cbd', 'chd', 'cdd'):
            m = re.fullmatch(r'(.+)\((r\d+)\)', a[1]); W.append(enc(op, rt=reg(a[0]), ra=reg(m.group(2)), imm=val(m.group(1)) >> 4 if op in ('lqd', 'stqd') else val(m.group(1))))
        elif op in ('lqa', 'stqa'): W.append(enc(op, rt=reg(a[0]), imm=val(a[1]) >> 2))
        elif op in ('lqr', 'stqr', 'brnz', 'brz', 'brsl', 'brhz', 'brhnz'): W.append(enc(op, rt=reg(a[0]), imm=(val(a[1]) - pc) >> 2))
        elif op == 'br': W.append(enc(op, imm=(val(a[0]) - pc) >> 2))
        elif op in ('ila', 'il', 'ilhu', 'iohl', 'ilh'): W.append(enc(op, rt=reg(a[0]), imm=val(a[1])))
        elif op in ('ai', 'andi', 'ori', 'ceqi', 'cgti', 'clgti', 'rotqbyi', 'shlqbyi', 'rotqmbyi', 'shli', 'roti', 'rotmi', 'rotmai', 'sfi', 'andbi'): W.append(enc(op, rt=reg(a[0]), ra=reg(a[1]), imm=val(a[2])))
        elif op in ('a', 'sf', 'and', 'or', 'xor', 'nor', 'ceq', 'cgt', 'clgt', 'rotqby', 'shlqby', 'lqx', 'stqx', 'cwx', 'chx', 'andc', 'fa', 'fs', 'fm'): W.append(enc(op, rt=reg(a[0]), ra=reg(a[1]), rb=reg(a[2])))
        elif op in ('selb', 'shufb'): W.append(enc(op, rt=reg(a[0]), ra=reg(a[1]), rb=reg(a[2]), rc=reg(a[3])))
        elif op in ('wrch',): W.append(enc(op, rt=reg(a[1]), imm=val(a[0])))
        elif op in ('rdch', 'rchcnt'): W.append(enc(op, rt=reg(a[0]), imm=val(a[1])))
        elif op in ('bi', 'bisl'): W.append(enc(op, rt=reg(a[0]) if op == 'bisl' else 0, ra=reg(a[-1])))
        elif op in ('nop', 'lnop', 'sync', 'dsync', 'stop'): W.append(enc(op))
        else: raise ValueError(l)
    return W, sym
