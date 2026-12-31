"""mkover.py out [name=value ...]: nuge_physics with fast ways in an overlay: out_res.bin (program with the resident words), out_ovl.bin (overlay), out.json (words, addresses)"""
import time, json; sys_path = None
from spuopt import *; from lst import image; import physglue as G; from spuisa import enc
def glue_regs(p, R, ovl, S):
    """the glue writes only registers that the replaced call destroys anyway or that nobody reads behind it"""
    wr = set(dec(x).dst for a, x in R.items() if a != G.STATE) | set(range(50, 57)); wr -= {None, 0, 1}
    L = p.livein(G.CALL + 4); bad = [r for r in wr if L >> r & 1]; assert not bad, bad
def make(o, path, out, verbose=0):
    t0 = time.time(); data = image('phys'); rom = (0x15940, 0x15cb0); te = 0x15940; size = int(o.get('size', 0x7000)); ovl = G.TOP - size; ea = int(str(o.get('ea', '0xda8000')), 0); limit = int(str(o.get('limit', ovl - G.HEAPBASE - 0x2000)), 0)
    assert size % 256 == 0 and size // 2 <= 0x4000; F, R, C, S = G.glue(ovl, size // 2, ea, limit); w = list(words(data))
    for q in (F, R, C):
        for a, x in q.items(): w[(a - 0x4000) >> 2] = x
    res = struct.pack('>%dI' % len(w), *w); open(out + '_res.bin', 'wb').write(res)
    w2 = list(words(data))                                                                   # what the compiler and the checker look at: the program without the glue (it changes no register that is needed behind its call, see glue_regs)
    for a, x in F.items(): w2[(a - 0x4000) >> 2] = x
    p = Prog(struct.pack('>%dI' % len(w2), *w2), text_end=te).analyse(); glue_regs(p, R, ovl, S)
    s = sel.choose(p, path, avoid=G.AVOID, maxlen=int(o.get('maxlen', 300)), keep=float(o.get('keep', 0.3)), dens=float(o.get('dens', 60)), budget=int(o.get('budget', 30000)), rounds=int(o.get('rounds', 300)))
    T = sorted(s.T, key=lambda t: -t.work / (len(t.pcs) + 20)); done = []
    for t in T:
        r = compile_trace(p, t, rom)
        if r is not None: done.append(r)
    while True:                                                                              # as many as fit
        h = 64 + 16 * (len(done) + 2); W, head_ = link(p, done, ovl + h)
        if h + 4 * len(W) <= size: break
        done.pop()
    if checkall(p, done, W, head_, ovl + h, rom): raise SystemExit('a trace is wrong')
    tab = [(pc, enc('br', imm=(a - pc) >> 2), p.W[(pc - 0x4000) >> 2]) for pc, a in sorted(head_.items())]; assert not any(a in G.AVOID for a, _, _ in tab)
    tab.append((G.STATE, 1, 0)); O = G.head(ovl, tab); assert len(O) * 4 == h, (len(O) * 4, h); O += W; O += [0] * ((size >> 2) - len(O)); open(out + '_ovl.bin', 'wb').write(struct.pack('>%dI' % len(O), *O))
    json.dump({'first': {'%x' % a: '%08x' % x for a, x in F.items()}, 'resident': {'%x' % a: '%08x' % x for a, x in R.items()}, 'call': {'%x' % a: '%08x' % x for a, x in C.items()}, 'ovl': '%x' % ovl, 'size': size, 'ea': '%x' % ea, 'limit': limit, 'heads': ['%x' % a for a, _, _ in tab]}, open(out + '.json', 'w', newline='\n'), indent=1)
    s2 = sel.Selector(p, path); s2.T = [r.t for r in done]; s2.renum(); cov = s2.stat(); m = sum(r.nwords for r in done)
    print('%s: %d traces, covered %.1f %%, %d bytes (main %d, exits %d) of %d, limit %d; %.1f s' % (out, len(done), 100 * cov, 4 * len(W), 4 * m, 4 * (len(W) - m), size, limit, time.time() - t0), flush=True); return p, done
if __name__ == '__main__':
    o = dict(x.split('=') for x in sys.argv[2:]); path = np.fromfile(o.get('path', '../path_physr.bin'), np.uint16); make(o, path, sys.argv[1])
