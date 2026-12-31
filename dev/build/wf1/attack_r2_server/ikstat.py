"""ikstat.py: which objects can have active inverse kinematics; what 68c7cc answers now and after the time has gone on"""
import sys, struct, os, collections; os.environ['OPENBLAS_NUM_THREADS'] = '1'; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src']; import ppcrun
for snap in ('fire', 'r20c'):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.option('strict', 1); m.thread('server')
    O = []
    for e in range(1024):
        for k, a in (('server', m.call(0x5b8b04, e).r3 & 0xffffffff), ('client', m.call(0x5b91c8, e, 0).r3 & 0xffffffff)):
            if a: O.append((k, e, a))
    m.reset(); T = m.r32(0x22c7bcc); C = collections.Counter(); D = collections.Counter(); act = []
    dv = m.r32(0x2830f38 + 216); print(snap, 'time', T, 'init byte', m.read(0x2830f38, 1).hex(), 'switch variable at %x' % dv, 'value', m.call(0x621b54, dv, check=False).r3 & 0xffffffff if dv else None)
    for k, e, a in O:
        q = m.read(a, 160); fl, = struct.unpack_from('>H', q, 156); st, = struct.unpack_from('>I', q, 4); num, = struct.unpack_from('>H', q, 148); nb, = struct.unpack_from('>H', q, 152); nm = q[154]
        s = m.read(st, 1360) if st else None; w = struct.unpack_from('>HhB', s) if s else None; t = struct.unpack_from('>i', s, 1356)[0] - T if s else None
        C[(k, 'off' if fl & 128 else '', 'decided' if fl & 8 else '', 'ACTIVE' if fl & 16 else '', 'state' if st else 'none')] += 1
        r = m.call(0x68c7cc, a, check=False); r0 = r.r3 & 1 if r.stop == 'ret' else r.stop; m.reset()
        m.w32(0x22c7bcc, T + 20); r = m.call(0x68c7cc, a, check=False); r1 = r.r3 & 1 if r.stop == 'ret' else r.stop; n1 = r.n; m.reset(); D[(k, 'now', r0, '20 ms later', r1)] += 1
        if r0 == 1 or r1 == 1: act.append((k, e, '%x' % a, 'bones', nb, 'models', nm, 'flags %x' % fl, 'state', '%x' % st, w, 'time', t, 'now', r0, 'later', r1, n1))
    for x in sorted(C.items(), key=str): print('  ', x)
    for x in sorted(D.items(), key=str): print('  ', x)
    print('   active ones:', len(act)); [print('     ', x) for x in act[:12]]; m.close()
