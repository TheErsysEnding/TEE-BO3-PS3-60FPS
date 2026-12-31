"""clock.py snap base|ents|name=image.bin,... [lines] [mark=..]: clock model of the picture with the accepted new programs (r_dpvs_static of r2_waitdraw, cut 15/60 of the effects, the figures' cache) and mine
 scale:name=x scales the run time of a job kind (what if)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from vari import *
W1 = '@BO3@/build/wf1/'; REC = {'r_dpvs_static': 0x1cc58c4, 'r_sceneents_model': 0x19740e4, 'entity_offload_spu': 0xf1c4ec, 'r_add_bsp': 0x1cc570c, 'r_add_bsp_sun': 0x1cc5734, 'r_add_staticmodel': 0x1cc575c, 'r_add_staticmodel_sun': 0x1cc5784, 'r_dpvs_dynmodel': 0x1cc58ec, 'dobj_skel': 0x1cc5a2c, 'dobj_skin': 0x1cc5a54, 'model_skel': 0x1cc5a7c, 'r_model_skin': 0x1cc589c}
def image(name, f):
    b = open(f, 'rb').read()
    def g(S):
        a = getattr(S, 'free_', 0x41200000)
        if a == 0x41200000: S.m.map(a, 0x200000)
        S.m.write(a, b); S.m.w32(REC[name], a, len(b)); S.free_ = a + len(b) + 0xfff & ~0xfff
    return g
LO = float(next((x[3:] for x in sys.argv if x.startswith('lo=')), -.2)); HI = float(next((x[3:] for x in sys.argv if x.startswith('hi=')), 8))
BASE = [portsize(15, 60), image('r_dpvs_static', W1 + 'r2_waitdraw/dpvs/near.bin')]
def parts(s):
    F = list(BASE); sc = {}
    for x in s.split(','):
        if x in ('base', ''): continue
        if x == 'ents': F.append(image('r_sceneents_model', W1 + 'spe_ents/live/ents1.bin')); continue
        n, v = x.split('=')
        if n.startswith('scale:'): sc[n[6:]] = float(v)
        else: F.append(image(n, v))
    F.append(lambda S: setattr(S, 'scale', sc)); return F
if __name__ == '__main__':
    A = sys.argv[1:]
    for sn in A[0].split(','):
        for v in A[1].split(';'):
            S = one(sn, parts(v)); line(sn + ' ' + v[-60:], S); t0 = S.marks['fx_update']
            if 'show' in A or 'lines' in A: show(S, t0)
            if 'lines' in A:
                for n, a, x, y in sorted(S.lines, key=lambda q: q[2]):
                    if y > t0 + LO * MS and x < t0 + HI * MS: print('    %-28s issued %7.3f  %7.3f .. %7.3f  %6.3f' % (n, ((a or 0) - t0) / MS, (x - t0) / MS, (y - t0) / MS, (y - x) / MS))
            sys.stdout.flush()
