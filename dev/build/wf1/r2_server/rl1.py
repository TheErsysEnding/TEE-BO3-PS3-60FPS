"""rl1.py snap: every call of 5eec80: kind of entity, contents, DObj way, same box / sector / contents as stored, depth of the tree walk"""
import sys, collections, struct; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, cmpsv
snap=sys.argv[1]; m=sv.mk(snap); C=collections.Counter(); D=collections.Counter(); st={'n':None}; L=[]
def rel(m):
    e=m.regs.r[3]&0xffffffff; n=m.r32(e); s=(585<<16)+13264+32*n; lr=m.regs.lr&0xffffffff
    st['cur']=dict(e=e,n=n,type=m.read(e+359,1)[0],bm=m.read(e+467,1)[0]>>7,cont=m.r32(e+404),fl=m.r32(e+464)>>16,lk=(m.r32(e+476),m.r32(e+484)),lr=lr,sec=m.r32(s)>>16,old=m.read(s+4,28),link=m.read(e+466,1)[0]); L.append(st['cur']); return 'original'
def walk(m):
    s,mi,ma,c=[m.regs.r[i]&0xffffffff for i in(3,4,5,6)]; b=m.read(mi,12)+m.read(ma,12); q=L[-1]; q['new']=struct.pack('>I',c)+b; q['c']=c
    # walk
    if c:
        node=1; d=0; F=lambda a:struct.unpack('>f',m.read(a,4))[0]; B=struct.unpack('>6f',b)
        while 1:
            p=0x212d000+24*node; ax=m.r32(p+44)>>16; di=F(p+40); d+=1
            if not B[ax]<=di: ch=m.r32(p+48)>>16
            elif not B[ax+3]>=di: ch=m.r32(p+48)&0xffff
            else: q['strad']=1; break
            if not ch: q['strad']=0; break
            node=ch
        q['depth']=d; q['node']=node
    return 'original'
m.hook(0x5eec80,py=rel); m.hook(0x5a452c,py=walk)
for n,r in cmpsv.steps(m,snap):
    A=L[:]; L.clear(); print('==',n,len(A),'calls')
    T=collections.Counter()
    for q in A:
        k=[]
        if q['bm']: k.append('brush')
        if not q['cont']: k.append('contents 0')
        if q.get('c') is not None:
            same=q['new']==q['old']; k.append('all same' if same and q['node']==q['sec'] else 'same sector' if q.get('node')==q['sec'] else 'new link' if not q['sec'] else 'other sector')
            if q['node']==q['sec'] and int.from_bytes(q['old'][:4],'big')&~q['c']: k.append('bits lost')
            if not q['strad']: k.append('leaf')
        T[' '.join(k)]+=1
    print('   ',dict(T)); print('    type',dict(collections.Counter((q['type'],hex(q['cont']),q['fl']&6,'r' if not(q['lk'][0] and not q['lk'][1]) else 'b',hex(q.get('c') or 0)) for q in A).most_common(12)))
    dd=[q['depth'] for q in A if 'depth' in q]; print('    depth mean %.1f'%(sum(dd)/max(1,len(dd))),'callers',{hex(k):v for k,v in collections.Counter(q['lr'] for q in A).most_common(12)})
