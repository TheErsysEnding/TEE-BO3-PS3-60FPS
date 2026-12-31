"""mkpart.py live [other part.json ...]    -> live/part.json: for the running game: main program part + the two changed job programs + the culling program in the free code room at d66000 (nothing of the game's programs is overwritten;
                                              the job programs are switched by their address in the two records). The two job programs are taken out of the installed file build/$BUILD.elf (without BUILD: version 19), so everything that is
                                              built in there stays in; words of further live parts (part.json) that lie inside of them are put into the copies, too.
mkpart.py final                            -> final/part.json: for the patch (addparts.py / rec20gfx.sh, name@.../part.json): ONE part with all changed words, may be placed anywhere (the job program finds the culling program through a branch word)"""
import sys, os, json, struct; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; sys.argv = ['x']
sys.path.insert(0, '@BO3@/build/wf2/attack_order4/src/part'); import build2
P = '@BO3@/build/wf2/attack_order4/src/part/'; IM = {'r_model_skin': (0xbde180, 0x1cc589c), 'r_draw_lit': (0xb81e80, 0x1cc57fc)}; al = lambda a: a + 127 & ~127; NEWOLD = '%08x' % (0x48000001 | (0x953bf4 - 0x4039ac) & 0x3fffffc)
def limit():
    """the end of the command memory 379b00 -> 36fb00: two words of the main program, two in each drawing job (they compare it), and the way back of the vertex program converter of version 19 (379a80 -> 36fa80), all with their old words"""
    return [['58f934', '3c600038', '3c600037'], ['40fad0', '38639b00', '3863fb00'], ['b975ac', '41001bbc', '41001b3c'], ['b975b4', '60cd803c', '60fd803c'], ['bd8324', '41001bbc', '41001b3c'], ['bd832c', '60cd803c', '60fd803c'],
            ['dc4f3c', '3d400037', '3d400036'], ['dc4f4c', '614a9a80', '614afa80']]
def image(k):
    """job program k as it is in the installed file (BUILD), else version 19"""
    a, _ = IM[k]; org = open('@BO3@/build/spe/new/%s.bin' % k, 'rb').read(); b = os.environ.get('BUILD')
    if not b: return org, 0
    E = open('@BO3@/build/%s.elf' % b, 'rb').read(); ph, = struct.unpack_from('>Q', E, 32); n, = struct.unpack_from('>H', E, 56)
    for i in range(n):
        t, _, o, v, _, fs, _, _ = struct.unpack_from('>2I6Q', E, ph + 56 * i)
        if t == 1 and v <= a < v + fs: d = E[o + a - v:o + a - v + len(org)]
    return d, sum(d[i:i + 4] != org[i:i + 4] for i in range(0, len(org), 4))
def live(others, at=0xd66000, work=0x2c9e000):
    N = P + 'live/'; os.makedirs(N, exist_ok=True); cullea = at + 0x200; n = 0x3c00; skin = al(cullea + n); lit = al(skin + 0x3140); R = build2.build(cullea); ch = json.load(open(P + 'out/changes.json')); cnt = work + 0x80
    c = bytearray(R['cull']); assert struct.unpack_from('>4I', c) == (0x0c0a11ed, 1, 0, 0x36fb00); struct.pack_into('>2I', c, 4, 3, cnt); open(N + 'cull.bin', 'wb').write(c); used = []; inst = {}
    for k, (a, rec) in IM.items():
        org, inst[k] = image(k); d = bytearray(org)
        for x, o, w in ch[k]: assert struct.unpack_from('>I', d, x)[0] == o, '%s: at %x stands %s, not the word of version 19' % (k, a + x, d[x:x + 4].hex()); struct.pack_into('>I', d, x, w)
        for f in others:
            C = json.load(open(f)); names = C['variants'][max(C['variants'], key=lambda v: len(C['variants'][v]))]
            for q in names:
                for x, o, w in C['parts'][q]['places']:
                    x = int(x, 16) - a
                    if 0 <= x < len(d): assert d[x:x + 4] == org[x:x + 4] == bytes.fromhex(o), (f, q, hex(x)); d[x:x + 4] = bytes.fromhex(w); used.append(x)
        open(N + k + '.bin', 'wb').write(d)
    D = dict(SWITCH='work+0', HEAD='0x36fb00', AT=hex(at), SKIN=hex(skin), LIT=hex(lit), LIVE=1, LIMV='0x379b00')
    J = {'note': 'own index lists of the figures, test in the running game. After loading: words 1 (main program part, still off); then w32 1cc589c %x and w32 1cc57fc %x (the two changed job programs); switch: w32 %x n (n = 1 to 4 extra jobs, 0 = lists of the game). Counters at %x (12 words). Everything off: w32 %x 0, w32 1cc57fc b81e80, w32 1cc589c bde180, words 0' % (skin, lit, work, cnt, work),
         'at': '%x' % at, 'work': '%x' % work, 'parts': {'view': {'files': ['build/wf2/attack_order4/src/part/view.S'], 'defs': D, 'zero': 256, 'places': [['419978', '63c30000', 'bl cull_view'], ['4039ac', NEWOLD, 'bl cull_new']]}}, 'variants': {'0': [], '1': ['view']}}
    json.dump(J, open(N + 'part.json', 'w', newline='\n'), indent=1); print(J['note']); print('job programs out of', os.environ.get('BUILD', 'version 19'), '- words different from version 19 there:', inst, '- words of other live parts put into the copies:', len(used))
def final():
    N = P + 'final/'; os.makedirs(N, exist_ok=True); R = build2.build(0xd66200); open(N + 'cull.tmp', 'wb').write(R['cull']); os.replace(N + 'cull.tmp', N + 'cull.bin'); ch = json.load(open(P + 'out/changes.json')); D = dict(SWITCH='work+0', HEAD='0x36fb00', LIMV='0x36fb00')
    pl = [['%x' % (IM[k][0] + o), '%08x' % a, 'b cull_prog' if (k, o) == ('r_model_skin', 0x2390) else '%08x' % b] for k in IM for o, a, b in ch[k]]; assert sum(p[2] == 'b cull_prog' for p in pl) == 1
    J = {'note': 'own index lists of the figures, form for the patch: ONE part, may lie anywhere. In the part vpregen the file vpregen.c should be replaced by build/wf2/order/figpos/figpos.c (the same converter + a check of the position formula of every figure program of other maps, no definition needed).',
         'at': 'd66000', 'work': '2c9e000', 'final': True, 'parts': {'figlists': {'files': ['build/wf2/attack_order4/src/part/view.S'], 'defs': D, 'zero': 16, 'final': {'SWITCH': 2}, 'places': [['419978', '63c30000', 'bl cull_view'], ['4039ac', NEWOLD, 'bl cull_new']] + pl + limit()}}, 'variants': {'0': [], '1': ['figlists']}}
    json.dump(J, open(N + 'part.json', 'w', newline='\n'), indent=1); print('final part: culling program %d bytes, %d words of the two job programs, %d places' % (len(R['cull']), len(pl), len(J['parts']['figlists']['places'])))
def live4(at=0xd66000, work=int(os.environ.get('WORK', '2c9ee00'), 16)):          # work: 256 bytes, the statistics lie at work + 80 (2c9e000..2c9e1c0 belongs to the measuring tool since bo3zmt36s)
    """test form for a build that has the former version (order/v3) built in: only the three programs, new, at a free place; they are switched by the address in the two records of the job programs, nothing else is written"""
    N = P + 'live4/'; os.makedirs(N, exist_ok=True); W3 = {int(a, 16): (o, w) for a, o, w in json.load(open('@BO3@/build/wf2/order/v3/part.json'))['parts']['figlists']['places']}; b = os.environ['BUILD']
    n = 0x3c00; cullea = at; skin = al(cullea + n); lit = al(skin + 0x3140); R = build2.build(cullea); ch = json.load(open(P + 'out/changes.json')); c = bytearray(R['cull']); assert struct.unpack_from('>4I', c) == (0x0c0a11ed, 1, 0, 0x36fb00); struct.pack_into('>2I', c, 4, 3, work + 0x80); open(N + 'cull.bin', 'wb').write(c); cnt = {}
    for k, (a, rec) in IM.items():
        d = bytearray(image(k)[0]); org = open('@BO3@/build/spe/new/%s.bin' % k, 'rb').read(); cnt[k] = [0, 0]
        for x, o, w in ch[k]:
            have = d[x:x + 4].hex(); v3 = W3.get(a + x)
            if v3 and ' ' in v3[1]: assert have[:2] == '48' and not int(have, 16) & 3; w = 0x48000000 | (cullea - (a + x)) & 0x3fffffc
            else: assert have == (v3[1] if v3 else '%08x' % o), '%s: at %x stands %s' % (k, a + x, have)
            struct.pack_into('>I', d, x, w); cnt[k][0] += 1
        if k == 'r_model_skin': p, q = struct.unpack_from('>2I', d, 0x2390); assert p + q & 0xffffffff == cullea, (hex(p), hex(q))
        cnt[k][1] = sum(d[i:i + 4] != org[i:i + 4] for i in range(0, len(org), 4)); open(N + k + '.bin', 'wb').write(d)
    open(N + 'live4.S', 'w', newline='\n').write('# the three programs of the test: culling program, r_model_skin, r_draw_lit\n        .text\n        .globl fig4_cull, fig4_skin, fig4_lit\nfig4_cull: .incbin "%scull.bin"\n        .balign 128\nfig4_skin: .incbin "%sr_model_skin.bin"\n        .balign 128\nfig4_lit: .incbin "%sr_draw_lit.bin"\n        .balign 128\n' % (N, N, N))
    J = {'note': 'own index lists of the figures, version 4 (surfaces with nothing left are not drawn at all, the others get the new list without a jump), test in a running build that has version 3 built in. on: w32 1cc589c %x ; w32 1cc57fc %x   off (version 3): w32 1cc57fc b81e80 ; w32 1cc589c bde180   counters: r32 %x 12' % (skin, lit, work + 0x80),
         'at': '%x' % at, 'work': '%x' % work, 'parts': {'figs4': {'files': ['build/wf2/attack_order4/src/part/live4/live4.S'], 'defs': {}, 'zero': 256, 'places': []}}, 'variants': {'0': [], '1': ['figs4']}}
    json.dump(J, open(N + 'part.json', 'w', newline='\n'), indent=1); print(J['note']); print('programs out of', b, {k: '%d words of mine, %d words different from version 19' % tuple(v) for k, v in cnt.items()})
if A[0] == 'live': live(A[1:])
elif A[0] == 'live4': live4()
else: final()
