"""wholine.py: which instructions of the main processor use fields da200..da2cc of the frontend struct (addis +14 (e) then a negative offset, or whole displacement)"""
import sys,struct; sys.path.insert(0,'@BO3@/build/wf2/attack_models_b'); from ext import Elf
E=Elf('@BO3@/build/patch/zm_t33s.elf')
va,fs,o,ms=E.S[0]; T=E.f[o:o+fs]; W=struct.unpack('>%dI'%(len(T)//4),T[:len(T)//4*4])
import collections; H=collections.defaultdict(list)
for i,w in enumerate(W):
    op=w>>26; d=w&0xffff
    if not 0xa200<=d<0xa2cc: continue
    if op not in(14,32,33,34,36,37,38,40,44,46,47,48,50,52,54,24,58,62): continue
    ra=w>>16&31
    # look back for addis ra, x, 14 (0xe) within 40 instructions
    ok=None
    for j in range(i-1,max(0,i-60),-1):
        v=W[j]
        if v>>26==15 and (v>>21&31)==ra: ok=v&0xffff; break
        if v>>26==14 and (v>>21&31)==ra: break
    if op==24: # ori: address built with lis/ori
        ra=w>>21&31
        for j in range(i-1,max(0,i-60),-1):
            v=W[j]
            if v>>26==15 and (v>>21&31)==ra: ok=v&0xffff; break
    if ok in (0xe,0xd): H[d if op!=24 else d].append((va+4*i,op,ok))
for d in sorted(H): print('%x'%(0xd0000+d), ' '.join('%x(%d%s)'%(a,op,'' if k==0xe else ':%x'%k) for a,op,k in H[d][:24]), len(H[d]))
