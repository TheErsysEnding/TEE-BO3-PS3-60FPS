"""lists2e.py: both 2D lists (view's own and the common one) and the split screen fields in the snapshots"""
import sys; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun; from lists2d import parse, show
import glob, os
for sn in sorted(os.path.basename(x) for x in glob.glob('@BO3@/logs/snap/*') if os.path.isdir(x)):
    try: m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn)
    except Exception as e: print(sn, 'no', str(e)[:60]); continue
    try:
        print('==', sn, 'back end frame [404:32000] %x' % m.r32(0x1947d00), 'flag 40(1987520) = %x' % m.r32(0x1987548), 'target byte 36 %02x 37 %02x' % (m.read(0x1987544, 2)[0], m.read(0x1987545, 1)[0]))
        for fb in (0x1997400, 0x1a8ac80):
            for nm, l in (('view', None), ('common', None)):
                vp = m.r32(fb + 0xda2cc); l = m.r32(vp + 1888) if nm == 'view' and vp and m.mapped(vp, 4) else m.r32(fb + 0xdaae0) if nm == 'common' else 0
                if not l or not m.mapped(l, 0x40): print('  frame %x %s: list %x' % (fb, nm, l)); continue
                b = m.read(l, 0x8000); L, e = parse(b); print('  frame %x %s: list %x views %d players %d, %d commands %s | %s' % (fb, nm, l, m.r32(fb + 0xda2c8), m.r32(fb + 0xdac68), len(L), e, show(L)[:300]))
    except Exception as e: print('  ', e)
    m.close()
