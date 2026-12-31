"""mklist.py [fire|r20]: the records for the shortener job as the real drawing loop of the game writes them for the effect surfaces, original (old) and with the marks per draw (new, switch word 0) and (off, switch word 8): sh/<name>_<sn>.mem = everything the loop and the loader changed, for MEMF of sh/jobsim.c; the records lie where the loop has written them (4001xxxx)
uses fx's t_hooks.py with the machine code of attack_sprite/part.json (like pd/t_hooks_final.py)"""
import sys, os, json, struct, pickle; os.environ['BUILD'] = 'bo3zm19s'; A = sys.argv[1:]; H0 = '@BO3@/build/wf2/attack_sprite/'; sys.path[:0] = ['@BO3@/src']; sys.argv = ['x']; import partlive as pl; pl.O = H0 + 'x/obj/'
C = json.load(open(H0 + 'part.json')); B, V, info = pl.make(C); at = B[2][0]; wk = int(info['fxp']['work'], 16); code_ = B[2][1]; W = dict(V['1']); sym_ = {l.split()[2]: int(l.split()[0], 16) for l in pl.run(pl.BIN + 'nm.exe', pl.O + 'fxp.elf').splitlines() if len(l.split()) == 3}
s = open('@BO3@/build/wf2/fx/pd/t_hooks.py', encoding='utf8').read(); a = s.index("E=open("); b = s.index("def machine(new):"); s = s[:a] + s[b:]
s = s.replace('AT,WK=0xd3c000,0x2c9e000', 'AT,WK=%d,%d' % (at, wk)).replace("for a,o,n in PL[1:3]: a=int(a,16); assert m.r32(a)==int(o,16),'%x'%a; m.w32(a,branch(a,n))", "for a in (0x3ddf9c,0x3de0d0): m.w32(a,W[a])")
s = s.replace("['wsl','-e','cat','/tmp/fxjob/%s_%s.out'%(v,sn)]", "['cmd','/c','type',(H0+'x/%s_%s.out'%(v,sn)).replace('/','\\\\')]"); assert 'W[a]' in s and 'H0+' in s and 'AT,WK=%d' % at in s
s = s[:s.index("mo,FE,To,Ko,Do,_=run(0)")]                                                    # only the functions
g = dict(globals(), code=code_, sym=sym_, __name__='t'); sys.argv = ['x'] + A[:1]; exec(compile(s, 't_hooks', 'exec'), g); sn = A[0] if A else 'fire'; Z = g['Z']; REC = Z + 0x10000; B_ = Z + 0xa000
for name, new, sw in (('old', 0, 0), ('off', 1, 8), ('new', 1, 0)):
    m, FE, T, K, D, n = g['run'](new, sw); end = m.r32(B_ + 36); L = []
    for a, o, x in m.changed(): L.append((a, x))
    L.append((at, m.read(at, len(code_)))); L.append((Z, m.read(Z, 0x80000))); L += [(a, m.read(a, 4)) for a in (0x3ddf9c, 0x3de0d0)]
    with open(H0 + 'sh/%s_%s.mem' % (name, sn), 'wb') as f:
        for a, x in L:
            if 0x10000 <= a < 0x30d0000 or 0x30000000 <= a < 0x39f00000 or Z <= a < Z + 0x80000: f.write(struct.pack('>2I', a, len(x)) + x)
            else: print('left out %x %d' % (a, len(x)))
    pickle.dump(dict(start=REC, end=end, draws=D), open(H0 + 'sh/%s_%s.pkl' % (name, sn), 'wb')); print(name, 'records', n, 'from %x to %x' % (REC, end), 'changed pieces', len(L), sum(len(x) for a, x in L), 'bytes'); m.close()
