"""mkbase.py: r_draw_depth as in version 19 / 20 with the words of the other new parts: base20.bin (join of attack_post, grenze of mem), base20m.bin (+ sim's counters for movable models, switched on)"""
import struct, json
E=open('@BO3@/build/bo3zmt26s.elf','rb').read(); S=[struct.unpack_from('>2I6Q',E,struct.unpack_from('>Q',E,32)[0]+56*i) for i in range(5)]; A0=0xbc8280; N=0x15f00
o=next(o+A0-v for t,fl,o,v,p,fs,ms,al in S if t==1 and v<=A0<v+fs); old=open('@BO3@/build/spe/r_draw_depth.bin','rb').read(); d=bytearray(E[o:o+len(old)]); print('version 19/20 against the original:',sorted({'%x'%(a&~0xff) for a in range(0,len(old),4) if d[a:a+4]!=old[a:a+4]}),len(old))
def put(P,name):
    for a,ow,nw in P:
        x=int(a,16)-A0
        if not 0<=x<len(d): continue
        assert struct.unpack_from('>I',d,x)[0]==int(ow,16),(name,a,'%08x'%struct.unpack_from('>I',d,x)[0],ow); struct.pack_into('>I',d,x,int(nw,16))
put([['bc9ea4','7c000d0b','0f3cb18b'],['bc9eac','0922c596','0822cd16'],['bc9ed4','0838078a','0823c78a']],'join')
W=json.load(open('@BO3@/build/live/all13.json')); put([w for w in W['words'] if 0xbc8280<=int(w[0],16)<0xbc8280+len(old)],'grenze'); open('@BO3@/build/wf2/shadow/cut/base20.bin','wb').write(d)
for p in ('beweg_move','beweg_count','beweg_ask'): put(W['parts'][p]['places'],p)
open('@BO3@/build/wf2/shadow/cut/base20m.bin','wb').write(d); print('ok')
