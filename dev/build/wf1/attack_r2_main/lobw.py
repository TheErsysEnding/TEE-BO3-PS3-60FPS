"""what does 50feb4 write (interpreter, both snapshots), and who in the program names these addresses"""
import sys; sys.path.insert(0,'@BO3@/src'); from base import *
sa=sys.argv; import importlib; sys.argv=['x']; import xref; sys.argv=sa
for snap in ('r20c','fire'):
    m=mk(snap,'main')
    d=m.r32(0x1f2c674); print(snap,'switch',hex(d),m.read(d,24).hex() if d else '', m.read(m.r32(d),24) if d and m.mapped(m.r32(d),24) else '')
    for arg in (0,1):
        m.write(0x7ffff000,b'') if 0 else None
        r=m.call(0x5102a4-0,arg,check=False,limit=10**7) if 0 else m.call(0x50feb4,arg,check=False,limit=10**7); print(' call',arg,r.n,m.where(r)[:100])
        # wipe: which words are written? (fill first with a pattern is not possible, so take the write log)
        ch=m.changed(); print('  changed',[(hex(a),len(b)) for a,o,b in ch][:20]); m.reset()
    # everything it writes: run with the area before zeroed
    lo,hi=None,None
    for a,o,b in m.changed(): pass
    m.close()
