"""fdline.py: words around the counter of the command memory (fd + da268) and the description of the pool (fd + ca500) in every snapshot"""
import sys,struct; sys.dont_write_bytecode=True; sys.path.insert(0,'@BO3@/build/wf2/models'); import snap
for s in ('r20','r20c','fire','frame1','frame2','frame3'):
    try: S=snap.Snap(s)
    except Exception as e: print(s,repr(e)[:200]); continue
    for fd in (0x1a8ac80,0x1997400):
        for off,n in ((0xca500,8),(0xda200,40)):
            try: print(s,'%x'%fd,'%x'%off,' '.join('%x'%x for x in S.W(fd+off,n)))
            except Exception as e: print(s,'%x'%fd,'%x'%off,repr(e)[:100])
