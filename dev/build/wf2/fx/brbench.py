"""brbench.py set[,set] [rounds] [scene]: what does a real jump (IF) in a pixel program cost and bring? (runner of src/fpbench.py: test programs in place of the edge smoothing pass, 960x720 pixels)
brbench.py list [set ...] = print only (offline).
Set zweig: a block of 38 MADs (1 cycle each) is skipped in every second square of a chess board with squares of n pixels ('karo n'). If the chip works on blocks of pixels of a certain size,
'karo n' costs half of the block for large n and the whole block for small n; the change tells the size of the blocks. 'if wahr' = nobody skips (price of the jump), 'if falsch' = all skip.
Set kil: the same squares, but the pixels are thrown away with KIL in front of the block (does the chip stop calculating dead pixels?).
Set texif: the real case: texture read, condition from the texture, jump over a block of 10, 20, 38 MADs, all skip / nobody skips."""
import sys
src = open('@BO3@/src/fpbench.py', encoding='utf8').read()
cut = src.index('def variants(names):')
more = r'''
MADS = lambda n: rep(n, one('MAD', 'R2', 'R2', 'R3', 'R4'))
qs = lambda L: sum(2 if K else 1 for w, K in L)
def IF(pre, body, cond='NE', sw='xxxx'):
    """pre + IF (cond on the condition register) body ENDIF; the program starts with T0 + INI, so the places are counted from there"""
    at = qs(T0 + INI + pre) + 1; end = at + qs(body)
    return pre + [([0x42400000, CO[cond] << 18 | sum(X.index(c) << 21 + 2 * i for i, c in enumerate(sw)), 0x80000000 | end * 4, end * 4], None)] + body
def karo(n):
    """condition register x = 1 in every second square of n x n pixels"""
    return [ins('MUL', 'R0.xy', 'WPOS', (.5 / n, .5 / n)), ins('FRC', 'R0.xy', 'R0'), ins('SLT', 'R0.xy', 'R0', (.5, .5)), ins('ADD', 'R0.x', 'R0.x', '-R0.y', cc=1)]
def halb(c): return [ins('MOV', 'R0.xy', 'WPOS'), ins('MOV', 'R0.xy', 'R0'), ins('SLT', 'R0.xy', 'R0', (480, 360)), ins('MOV', 'R0.x', 'R0.' + c, cc=1)]
def fest(v): return [ins('MUL', 'R0.xy', 'WPOS', (.5 / 32, .5 / 32)), ins('FRC', 'R0.xy', 'R0'), ins('SLT', 'R0.xy', 'R0', (.5, .5)), ins('MOV', 'R0.x', (v, v, v, v), cc=1)]
B = MADS(38)
S['zweig'] = dict([('ohne if, 38 mad', karo(32) + B), ('ohne if, 0 mad', karo(32)), ('if wahr', IF(fest(1), B)), ('if falsch', IF(fest(0), B))] + [('karo %d' % n, IF(karo(n), B)) for n in (4, 8, 16, 24, 32, 48, 64, 96, 128, 192)] + [('links rechts', IF(halb('x'), B)), ('oben unten', IF(halb('y'), B))])
KP = lambda cond: [ins('KIL', 'R0', no=1, cond=(cond, 'xxxx'))]
S['kil'] = dict([('kil keiner', fest(0) + KP('NE') + B), ('kil alle', fest(1) + KP('NE') + B)] + [('kil karo %d' % n, karo(n) + KP('NE') + B) for n in (16, 64)])
TX = lambda v: [ins('TEX', 'H4', 'TEX0'), ins('SGE', 'H4.x', 'H4.x', (v, v, v, v), cc=1)]
S['texif'] = dict([('tex, %d mad ohne if' % n, TX(0) + MADS(n)) for n in (0, 10, 20, 38)] + [('tex, if wahr, %d mad' % n, IF(TX(0), MADS(n))) for n in (10, 20, 38)] + [('tex, if falsch, %d mad' % n, IF(TX(9), MADS(n))) for n in (10, 20, 38)] + [('tex, if hell>%.2f, 38 mad' % v, IF(TX(v), B)) for v in (.02, .05, .1, .2)])
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
code = src[:cut] + more + src[cut:]
code = code.replace("assert len(b) <= LEN and len(dec(b)[0]) == len(L) + (0 if n == 'base' else 7)", "assert len(b) <= LEN and len(dec(b)[0]) == len(L) + (0 if n == 'base' else 7), (len(b), LEN); SHOW and k in SHOW and print('\\n'.join(dec(b)[0]))")
code = code.replace("if __name__ == '__main__' and A and A[0] == 'list':", "SHOW = ['karo 32', 'tex, if falsch, 10 mad', 'kil karo 64'] if A and A[0] == 'list' and 'show' in A else []; A = [a for a in A if a != 'show']\nif __name__ == '__main__' and A and A[0] == 'list':", 1)
exec(compile(code, 'fpbench.py', 'exec'), {'__name__': '__main__'})
