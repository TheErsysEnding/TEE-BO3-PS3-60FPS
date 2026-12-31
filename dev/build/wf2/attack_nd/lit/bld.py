"""bld.py [json]: the live file (own copy) as partlive builds it, over the program file of BUILD: images of the job program without / with the words, translated for the simulator as 'ao' and 'an'"""
import sys, os, json, struct; A=sys.argv[1:]; os.environ.setdefault('BUILD','bo3zmt36s'); sys.argv=['x']; ROOT='@BO3@/build/wf2/attack_nd/'
sys.path[:0]=[ROOT+'lit','@BO3@/src','@BO3@/src/layout']; os.chdir('@BO3@/src'); import partlive as pl; from jr import *; import pickle
JS=ROOT+(A[0] if A else 'live/ndmarks.json')
def make(js=JS):
    pl.O=os.path.dirname(js)+'/'; B,V,info=pl.make(json.load(open(js))); return B,V,info
def program(ea=EXE,n=0x20660): return b''.join(P32(pl.old(ea+4*i)) for i in range(n//4))
if __name__=='__main__':
    B,V,info=make(); base=program(); d=bytearray(base); other=[]; k=0
    for a,w in V['1']:
        if EXE<=a<EXE+len(d): struct.pack_into('>I',d,a-EXE,w); k+=1
        else: other.append((a,w))
    print('blocks',[('%x'%a,len(b)) for a,b in B],'words in the job',k,'other',len(other),info)
    pickle.dump((B,V,info,base,bytes(d),other),open(ROOT+'lit/bld.pkl','wb'))
    at=int(json.load(open(JS))['at'],16); pc=[b for a,b in B if a==at][0]; n=struct.unpack('>I',bytes(d)[0x17ee0:0x17ee4])[0]>>7&0xffff; print('piece %d bytes'%n); open(ROOT+'lit/pc.img','wb').write(pc[:n])
    r=build('ao',base) or build('an',bytes(d),[ROOT+'lit/pc.img@34000']); sys.exit(r)
