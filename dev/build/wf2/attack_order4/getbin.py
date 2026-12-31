"""getbin.py: takes the job programs out of the complete test build of order (patchtest/out.elf) and out of the lead's newest build (zm_t35s = version 3) and checks every word of the part.
bin/lit4 skin4 cull4 = version 4; lit3 skin3 cull3 = version 3 (zm_t35s); lit0 skin0 = the same build without the figure lists"""
import struct,json,hashlib,sys
W='@BO3@/build/'; O=W+'wf2/order/'; B=W+'wf2/attack_order4/bin/'
class E:
    def __init__(s,p):
        d=s.d=open(p,'rb').read(); n=struct.unpack_from('>H',d,56)[0]; ph=struct.unpack_from('>Q',d,32)[0]; s.S=[struct.unpack_from('>2I6Q',d,ph+56*i) for i in range(n)]
    def r(s,a,n=4):
        for t,fl,o,v,p_,fs,ms,al in s.S:
            if t==1 and v<=a<v+fs: return s.d[o+a-v:o+a-v+n]
        raise KeyError(hex(a))
LIT,SK=(0xb81e80,132704),(0xbde180,12608)
part=json.load(open(O+'part/final/part.json')); pl=part['parts']['figlists']['places']; sh=hashlib.sha1(open(O+'part/final/part.json','rb').read()).hexdigest()
n=E(O+'patchtest/out.elf'); q=json.load(open(O+'patchtest/out.parts.json')); f=q['figlists_figlists']; prog=int(f['sym']['cull_prog'],16); o=E(W+'patch/zm_t35s.elf'); qo=json.load(open(W+'patch/zm_t35s.parts.json')); qo=qo['parts']; k3=[k for k in qo if 'figs' in k]; print('part.json',sh[:12],'places',len(pl),'cull_prog %x'%prog,'version 3 is part',k3)
L4,S4=bytearray(n.r(*LIT)),bytearray(n.r(*SK)); L0,S0=bytearray(L4),bytearray(S4); bad=0
for a,old,new in pl:
    a=int(a,16)
    if ' ' in new: t=int(f['sym'][new.split()[1]],16); new='%08x'%(0x48000000|(t-a)&0x3fffffc|(new[:2]=='bl'))
    if n.r(a).hex()!=new: bad+=1; print('word',hex(a),n.r(a).hex(),new)
    for (b,z),D in ((LIT,L0),(SK,S0)):
        if b<=a<b+z: D[a-b:a-b+4]=bytes.fromhex(old)
print('words that are not in the build:',bad)
p3=json.load(open(W+'live/all19.json'))['parts']; p3=[v for k,v in p3.items() if 'figs' in k]; assert len(p3)==1; L30,S30=bytearray(o.r(*LIT)),bytearray(o.r(*SK))
for a,old,new in p3[0]['places']:
    a=int(a,16)
    for (b,z),D in ((LIT,L30),(SK,S30)):
        if b<=a<b+z: D[a-b:a-b+4]=bytes.fromhex(old)
print('without the figure lists both builds have the same job programs:',L30==L0,S30==S0); c4=n.r(prog,0x3c00); print('culling program in the build = part/final/cull.bin:',c4==open(O+'part/final/cull.bin','rb').read()[:0x3c00].ljust(0x3c00,b'\0'))
p30=int(qo[k3[0]]['sym']['cull_prog'],16); org=[open(W+'spe/new/%s.bin'%x,'rb').read() for x in ('r_draw_lit','r_model_skin')]; print('words of other parts in r_draw_lit / r_model_skin:',[[hex(i) for i in range(0,len(x),4) if x[i:i+4]!=y[i:i+4]] for x,y in ((L0,org[0]),(S0,org[1]))])
for k,d in dict(lit4=L4,skin4=S4,cull4=c4,lit3=o.r(*LIT),skin3=o.r(*SK),cull3=o.r(p30,0x3c00),lit0=L0,skin0=S0).items(): open(B+k+'.bin','wb').write(d); print(k,len(d),hashlib.sha1(d).hexdigest()[:12],end='  ')
json.dump(dict(cull4=prog,cull3=p30,view=int(f['sym']['cull_view'],16),new=int(f['sym']['cull_new'],16)),open(B+'addr.json','w')); print()
r=lambda a:n.r(a).hex(); print('switch',f['switch'],r(int(f['switch']['SWITCH'],16)))
