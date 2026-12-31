"""Do the pixel programs of the map read .w of TEX1, TEX2, TEX3, TEX5 (the new vertex programs no longer write a zero there)?  Own decoder; pairs vertex program / pixel program out of all technique sets."""
import sys, struct, collections, json; sys.path.insert(0, '@BO3@/build/wf2/fpload')
sys.stdout.reconfigure(encoding='utf8')
import dump as D
S = D.Snap('r20c'); L = D.assets(S)
OP = {0:'NOP',1:'MOV',2:'MUL',3:'ADD',4:'MAD',5:'DP3',6:'DP4',7:'DST',8:'MIN',9:'MAX',10:'SLT',11:'SGE',12:'SLE',13:'SGT',14:'SNE',15:'SEQ',16:'FRC',17:'FLR',18:'KIL',19:'PK4',20:'UP4',21:'DDX',22:'DDY',23:'TEX',24:'TXP',25:'TXD',26:'RCP',27:'RSQ',28:'EX2',29:'LG2',30:'LIT',31:'LRP',32:'STR',33:'SFL',34:'COS',35:'SIN',36:'PK2',37:'UP2',38:'POW',39:'PKB',40:'UPB',41:'PK16',42:'UP16',43:'BEM',44:'PKG',45:'UPG',46:'DP2A',47:'TXL',49:'TXB',51:'TEXBEM',52:'TXPBEM',53:'BEMLUM',54:'REFL',55:'TIMESWTEX',56:'DP2',57:'NRM',58:'DIV',59:'DIVSQ',60:'LIF',61:'FENCT',62:'FENCB'}
AT = ['WPOS','COL0','COL1','FOGC','TEX0','TEX1','TEX2','TEX3','TEX4','TEX5','TEX6','TEX7','TEX8','TEX9','SSA']
def decode(b, swapped):
    """list of (op name, attribute, set of components read of the attribute); b = program bytes. The chip wants the two halves of every word exchanged."""
    out = []; k = 0; n = len(b) // 16
    while k < n:
        w = struct.unpack_from('>4I', b, 16 * k)
        if swapped: w = [x >> 16 | (x & 0xffff) << 16 for x in w]
        op = (w[0] >> 24 & 63) | (w[2] >> 31) << 6; mask = w[0] >> 9 & 15; at = w[0] >> 13 & 15; k += 1; con = False; rd = set()
        nsrc = 3
        for q in range(3):
            s = w[1 + q]; t = s & 3
            if t == 2: con = True
            if t != 1: continue
            sw = [s >> (9 + 2 * c) & 3 for c in range(4)]; nm = OP.get(op & 63, '?')
            if op & 64: continue                          # jump: no sources
            if nm in ('DP3', 'NRM'): u = (0, 1, 2)
            elif nm in ('DP2',): u = (0, 1)
            elif nm == 'DP2A': u = (0, 1) if q < 2 else (0, 1, 2, 3)
            elif nm in ('TEX',): u = (0, 1, 2)
            elif nm in ('RCP', 'RSQ', 'EX2', 'LG2', 'COS', 'SIN'): u = (0,)
            elif nm in ('MOV', 'MUL', 'ADD', 'MAD', 'MIN', 'MAX', 'SLT', 'SGE', 'SLE', 'SGT', 'SNE', 'SEQ', 'FRC', 'FLR', 'LRP', 'DDX', 'DDY'): u = [c for c in range(4) if mask >> c & 1]
            elif nm == 'DIV' or nm == 'DIVSQ': u = [c for c in range(4) if mask >> c & 1] if q == 0 else (0,)
            else: u = (0, 1, 2, 3)                        # TXP, DP4, KIL, packing ...: everything
            rd |= {sw[c] for c in u}
        if rd and at < 15: out.append((OP.get(op & 63, '?'), AT[at], rd))
        if con: k += 1
        if w[0] & 1: break
    return out
R = {}; n = collections.Counter(); W = collections.defaultdict(collections.Counter)
for x in L:
    t = D.load(S, x)
    if t is None:
        q = (x['size'] + 1) & 0xffff; a = x['vram']; b = None
        for base in (0xc0000000, 0):
            try: b = S.rd(base + a if a < 0x20000000 else a, 16 * q); break
            except Exception: b = None
        if b is None: n['fixed, not readable %x' % a] += 1; R[x['pool']] = None; continue
        d = decode(b, True); n['fixed'] += 1
    else: d = decode(bytes(t.prog), True); n['template'] += 1
    r = collections.defaultdict(set)
    for op, at, c in d: r[at] |= c
    R[x['pool']] = {k: ''.join('xyzw'[c] for c in sorted(v)) for k, v in r.items()}
    for k, v in R[x['pool']].items(): W[k][v] += 1
print(dict(n)); 
for k in AT:
    if k in W: print('%-5s' % k, dict(W[k].most_common()))
nm = {x['pool']: x['name'] for x in L}
for at in ('TEX1', 'TEX2', 'TEX3', 'TEX5'):
    l = [p for p, r in R.items() if r and 'w' in r.get(at, '')]; print(at + '.w is read by', len(l), [nm[p] for p in l][:12])
json.dump({'%x' % p: r for p, r in R.items() if r is not None}, open('fpreads.json', 'w'))
