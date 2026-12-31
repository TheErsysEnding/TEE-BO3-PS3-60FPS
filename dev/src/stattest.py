"""stattest.py [cases]: runs the original loop 5ee7f0..5ee914 and the one with stat.S on the PC (small interpreter for these instructions) with random marks: same calls, same end"""
import sys,re,random,subprocess; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import cload
M=0xffffffffffffffff; sx=lambda v,b: (v&((1<<b)-1))-((v>>(b-1)&1)<<b)
def parse(lines):
    P={}
    for l in lines:
        m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} ){0,4}\s*([a-z0-9_.+-]+)\s*([^<#]*)',l)
        if m: P[int(m[1],16)]=(m[2].rstrip('+-'),[x.strip() for x in m[3].strip().split(',')] if m[3].strip() else [])
    return P
ORIG=parse(l for l in open('@BO3@/build/zm.dis') if '5ee700'<=l[:6]<'5eea30' and l[6]==':')
AT=0xdd0000-0x400; b,sym=cload.build(['@BO3@/src/patch/stat.S'],AT,(),'stat') if 0 else (None,None)
def build():
    import os; t=open('@BO3@/src/patch/stat.S',encoding='utf8').read().replace(' .globl stat_scan\n',' .globl _start\n_start:\n .globl stat_scan\n',1); p='@BO3@/build/pred/stat.S'; open(p,'w',newline='\n').write(t); return cload.build([p],AT,(),'stat')
b,sym=build(); D=subprocess.run([cload.BIN+'objdump.exe','-d','@BO3@/build/pred/stat.elf'],capture_output=True,text=True).stdout
NEW=dict(ORIG); NEW.update(parse(l.replace('\t',' ') for l in D.splitlines() if re.match(r'\s*[0-9a-f]+:\t',l))); NEW[0x5ee854]=('b',[hex(sym['stat_scan'])])
def run(P,bits,n,start,answers,limit=10**8):
    CL=0x10000000; SP=0xd0010000; mem={}; R=[0]*32; C=[[0,0,0] for _ in range(8)]; calls=[]; ans=iter(answers)
    for i,w in enumerate(bits): mem[CL+344436+4*i]=w
    mem[CL+350580]=start; mem[CL+343828+8]=0x20000000; mem[0x20000014]=n; mem[0x2491580+124]=CL       # client 0
    R[1]=SP; R[26]=CL; R[28]=0; R[30]=0x2491580; R[25]=0; R[22]=R[23]=R[24]=R[31]=0; mem[SP+308]=0; pc=0x5ee7f0; cnt=0
    g=lambda s: int(s[1:]); 
    def cmp(k,a,b): C[k]=[a<b,a>b,a==b]
    while pc!=0x5ee914:
        o,a=P[pc]; nx=pc+4; cnt+=1; dot=o.endswith('.') ; o=o.rstrip('.')
        if o in('lis',): R[g(a[0])]=(sx(int(a[1],0),16)<<16)&M
        elif o=='li': R[g(a[0])]=int(a[1],0)&M
        elif o=='mr': R[g(a[0])]=R[g(a[1])]
        elif o=='ori': R[g(a[0])]=R[g(a[1])]|int(a[2],0)
        elif o in('addic','addi'): R[g(a[0])]=(R[g(a[1])]+int(a[2],0))&M
        elif o in('addc','add'): R[g(a[0])]=(R[g(a[1])]+R[g(a[2])])&M
        elif o=='subfc': R[g(a[0])]=(R[g(a[2])]-R[g(a[1])])&M
        elif o=='subfic': R[g(a[0])]=(int(a[2],0)-R[g(a[1])])&M
        elif o=='neg': R[g(a[0])]=-R[g(a[1])]&M
        elif o=='and': R[g(a[0])]=R[g(a[1])]&R[g(a[2])]
        elif o=='cntlzw': R[g(a[0])]=32-(R[g(a[1])]&0xffffffff).bit_length()
        elif o=='clrldi': R[g(a[0])]=R[g(a[1])]&(M>>int(a[2],0))
        elif o=='clrlwi': R[g(a[0])]=R[g(a[1])]&(0xffffffff>>int(a[2],0))
        elif o=='rlwinm':
            s,mb,me=[int(x,0) for x in a[2:5]]; v=R[g(a[1])]&0xffffffff; v=((v<<s)|(v>>(32-s)))&0xffffffff; assert mb<=me; R[g(a[0])]=v&((0xffffffff>>mb)&(0xffffffff<<(31-me)))
        elif o=='srawi': R[g(a[0])]=(sx(R[g(a[1])],32)>>int(a[2],0))&M
        elif o=='extsw': R[g(a[0])]=sx(R[g(a[1])],32)&M
        elif o=='slw': s=R[g(a[2])]&63; R[g(a[0])]=((R[g(a[1])]&0xffffffff)<<s)&0xffffffff if s<32 else 0
        elif o=='srw': s=R[g(a[2])]&63; R[g(a[0])]=(R[g(a[1])]&0xffffffff)>>s if s<32 else 0
        elif o in('cmpwi','cmpw'):
            k=0
            if a[0].startswith('cr'): k=int(a[0][2:]); a=a[1:]
            cmp(k,sx(R[g(a[0])],32),sx(R[g(a[1])],32) if o=='cmpw' else int(a[1],0))
        elif o in('lwz','stw'):
            m=re.match(r'(-?\d+)\((r\d+)\)',a[1]); x=(R[g(m[2])]+int(m[1]))&0xffffffff
            if o=='lwz': R[g(a[0])]=mem[x]
            else: mem[x]=R[g(a[0])]&0xffffffff
        elif o=='lwzx': R[g(a[0])]=mem[(R[g(a[1])]+R[g(a[2])])&0xffffffff]
        elif o=='stwx': mem[(R[g(a[1])]+R[g(a[2])])&0xffffffff]=R[g(a[0])]&0xffffffff
        elif o=='b': nx=int(a[0],16)
        elif o in('beq','bne','blt','bge'):
            k=0
            if a[0].startswith('cr'): k=int(a[0][2:]); a=a[1:]
            c=C[k]; t={'beq':c[2],'bne':not c[2],'blt':c[0],'bge':not c[0]}[o]
            if t: nx=int(a[0],16)
        elif o=='bl':
            assert int(a[0],16)==0x5ee584; calls.append((R[3],R[4]&0xffffffff,mem[(R[5])&0xffffffff],R[6]-R[1])); x=next(ans); 
            for r in(4,5,6,7,8,9,10,11,12,0): R[r]=0xdeadbeefdeadbeef
            R[3]=x
        elif o=='nop': pass
        else: raise SystemExit('unbekannt: %x %s %s'%(pc,o,a))
        if dot: cmp(0,sx(R[g(a[0])],64),0)
        pc=nx; assert cnt<limit
    return calls,R[22],sx(R[27],32),R[31],R[26],mem[CL+350580],mem[CL+350580-0] ,cnt
if __name__=='__main__':
    N=int(A[0]) if A else 600; random.seed(7); O=X=0
    for t in range(N):
        n=random.choice([1,31,32,33,64,100,random.randrange(1,2500),random.randrange(1,2500)]) if t%60 else 41000+t; W=(n+31)//32+1; k=t%6; bits=[0]*W
        def put(i): bits[i>>5]|=1<<(i&31)
        for _ in range([0,1,3,20,n//3+1,0][k]):
            s=random.randrange(n+8); [put(min(i,32*W-1)) for i in range(s,s+random.choice([1,1,4,8,59,60,61,130]))]
        if k==5: bits=[random.choice([0,0xffffffff,random.getrandbits(32)]) for _ in bits]
        start=random.choice([0,0,random.randrange(n+3),49152,50000]); ans=[random.random()>.04 and 1 or 0 for _ in range(n+9)]
        a=run(ORIG,bits,n,start,ans); c=run(NEW,bits,n,start,ans); O+=a[-1]; X+=c[-1]
        if a[:-1]!=c[:-1]: print('UNTERSCHIED Fall',t,n,start,a[:-1][1:],c[:-1][1:],len(a[0]),len(c[0])); sys.exit(1)
        if not t%60: print('Fall %d: %d Marken, %d Aufrufe, Befehle vorher %d, neu %d'%(t,n,len(a[0]),a[-1],c[-1]),flush=True)
    print(N,'Faelle gleich, Befehle zusammen vorher %d, neu %d'%(O,X))
