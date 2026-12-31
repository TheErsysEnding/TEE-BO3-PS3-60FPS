"""hidpot.py: how much of the steps 12 and 16..19 belongs to draws that give no visible pixel (upper limit for leaving hidden things out on the processor side)"""
import sys, collections
for f in sys.argv[1:]:
    L=open(f).read().split('\n'); H=L[0].split(); ix={h:i for i,h in enumerate(H)}; T=collections.defaultdict(collections.Counter)
    for l in L[1:]:
        c=l.split()
        if len(c)<len(H)-2: continue
        st=int(c[ix['step']]); 
        if st not in (11,12,14,15,16,17,18,19): continue
        g=lambda k:int(c[ix[k]]); vis=g('final') if st in (11,12) else g('visible'); k=(st,'skipped' if g('skipped') else 'seen' if vis else ('hidden' if g('raster') else 'no pixel'))
        t=T[k]; t['draws']+=1
        for q in ('idx','vert','vp24','vprun','tri','drawn','raster','quads'): t[q]+=g(q)
    print(f)
    for k in sorted(T): print('  ',k,dict(T[k]))
