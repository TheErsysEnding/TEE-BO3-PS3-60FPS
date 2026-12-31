"""mktab.py: table for flat.c, one byte per command register (word): 0 = the command goes out as it is and a condition (1e98) matters for it, 1 = constants 1efc, 2 = place of a program 1e9c, 3 = words of a program b80,
4 = goes out as it is, only state (a condition does not matter), 5 = condition 1e98, from 6 on: 5 + how many plain registers follow from here on (at most 250)"""
def action(r): return r<0x180 or r in (0x1a4,0x1a8,0x8e4,0x1d94,0x1e98,0x1efc,0x1e9c) or 0xa20<=r<0xa40 or 0xb80<=r<0xc00 or 0x1700<=r<0x1740 or 0x17c0<=r<0x1828 or 0x1d6c<=r<0x1d78 or 0x1fd0<=r<0x1fe0
def state(r): return r in (0x100,0x8e4,0x1710,0x1714) or 0xa20<=r<0xa40
P=[0]*2049
for x in range(2047,-1,-1): P[x]=0 if action(4*x) else min(250,P[x+1]+1)
T=[P[x]+5 if P[x] else 1 if 4*x==0x1efc else 2 if 4*x==0x1e9c else 3 if 0xb80<=4*x<0xc00 else 4 if state(4*x) else 5 if 4*x==0x1e98 else 0 for x in range(2048)]
if __name__=='__main__': open('@BO3@/build/wf2/mem/flat/spe/tab.h','w',newline='\n').write('static const u8 tab[2048] __attribute__((aligned(16))) = { '+','.join(map(str,T))+' };\n')
