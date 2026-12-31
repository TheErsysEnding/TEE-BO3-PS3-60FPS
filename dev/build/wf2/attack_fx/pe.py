from lib import *; from dump import *
S=snap()
for x in assets(S):
    if x['name'].startswith('effect_simple.hlsl#'):
        e=x.get('entry') or x.get('pool') or 0
        print(x['name'],{k:(hex(v) if isinstance(v,int) else v) for k,v in x.items() if k not in('name',)}, S.rd(x['data'],16).hex(' ',4))
