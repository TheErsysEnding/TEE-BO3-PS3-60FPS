"""slot.py: the shortener's table per template (512 places, no name inside): which templates of the map share a place with an effect template"""
from lib import *; import snapmem
from dump import assets
S=snap(); L=assets(S); key=lambda k:(k>>7^k>>17)&511
A=[x for x in L if x['data'] and not x['vram']] ; T=collections.defaultdict(list)
for x in A: T[key(x['data'])].append(x['name'])
print(len(A),'templates')
for x in A:
    if x['name'].startswith('effect_simple'): print(x['name'][19:27],hex(x['data']),'place',key(x['data']),'shared with',[n for n in T[key(x['data'])] if n!=x['name']])
for sn in ('r20c','fire','r20'):
    s=snapmem.Snap(sn)
    for a in (0x2c96100,0x2c96300,0x2c96000):
        try: b=s.rd(a,512); print(sn,hex(a),collections.Counter(b).most_common(5))
        except Exception as e: print(sn,hex(a),'not there',e)
    try: print(sn,'head',s.rd(0xdc8400,32).hex(' ',4))
    except Exception as e: print(sn,'no head',e)
