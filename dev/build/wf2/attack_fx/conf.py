"""conf.py: does any other part change my place, or use my code / work memory in a live test?"""
import json,glob,os
me=json.load(open('part/part_fxp.json')); P={x[0] for p in me['parts'].values() for x in p['places']}; a0=0xd3c000; a1=a0+os.path.getsize('part/fxp.bin'); w0,w1=0x2c9e000,0x2c9e000+48; n=0
for f in sorted(glob.glob('@BO3@/build/wf2/**/*.json',recursive=True)+glob.glob('@BO3@/build/live/all1*.json')):
    if 'attack_fx' in f: continue
    try: J=json.load(open(f,encoding='utf8'))
    except Exception: continue
    if not isinstance(J,dict) or 'parts' not in J or not isinstance(J['parts'],dict): continue
    n+=1; at=int(str(J.get('at','0')),16); wk=int(str(J.get('work','0')),16); q=set(); z=0; size=0
    for k,p in J['parts'].items():
        if not isinstance(p,dict): continue
        q|={str(x[0]).lower() for x in (p.get('places') if isinstance(p.get('places'),list) else [])}; z+=(int(p.get('zero',0) or 0)+127)&~127
        b=os.path.join(os.path.dirname(f),k+'.bin'); size+=os.path.getsize(b) if os.path.exists(b) else 0
    s=[]
    if q&P: s.append('same place %s'%(q&P))
    if at and at<a1 and at+max(size,4)>a0: s.append('code %x + %d'%(at,size))
    if wk and wk<w1 and wk+z>w0: s.append('work %x + %x'%(wk,z))
    if s: print(f.replace('@BO3@/build/',''),s)
print(n,'part files looked through; mine: code %x..%x work %x..%x'%(a0,a1,w0,w1))
