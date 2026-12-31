import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from hid import *
rec,js,st=sys.argv[1],sys.argv[2],int(sys.argv[3]); m,L,eye=table(rec,js)
slot={}
for d in L:
    if d.step==12:
        for v,n in d.rep: slot[(v>>4)&0xfffff]=d
S=[d for d in L if d.step==st and d.t and not d.t['skipped'] and d.t['visible']==0]; S.sort(key=lambda d:-d.t['vp24'])
print('lit draws without a visible pixel, biggest first: draw, vertices, instructions | depth draw no, raster, visible then | position | box of the pixels')
for d in S[:45]:
    z=slot.get((d.cond>>4)&0xfffff) if d.cond is not None else None; M=f32(d.C[376:380])
    print(d.no,d.k,d.obj,d.t['vp24'],d.t['vpinst'],'|',(z.no,z.t['raster'],z.t['visible']) if z else None,'|',np.round(M[3,:3]),'dist %d'%np.linalg.norm(M[3,:3]),'|',d.t['x0'],d.t['y0'],d.t['x1'],d.t['y1'])
