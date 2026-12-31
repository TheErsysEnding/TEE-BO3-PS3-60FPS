"""ev.py file..: overview of the runs of v4.sh"""
import re,sys,collections
for f in sys.argv[1:]:
    t=open(f,errors='replace').read(); C=t.split('=== ')[1:]; tot=collections.Counter(); bad=collections.Counter(); S=[]
    for c in C:
        h=c.split('\n')[0]; tot['cases']+=1
        for l in c.split('\n')[1:]:
            m=re.search(r'(\d+) random runs: draws with another list (\d+), runs with full memory (\d+)',l)
            if m: tot['random runs']+=int(m[1]); tot['runs with another list']+=int(m[2]); tot['runs with full memory']+=int(m[3])
            m=re.search(r'^\s+(\d+) x (.*?); (.*)',l)
            if m and 'depends on unknown data in the filter' not in l: bad[m[2]]+=int(m[1])
            if re.search('stopped|unknown word|without end|other content|only in|Segm|different|was changed',l) and 'different blocks' not in l: bad[l.strip()[:150]]+=1
            m=re.search(r'with filter ([\d.]+) ms.*?draws (\d+) \(unchanged (\d+), chip memory (\d+), new list (\d+) .*?empty (\d+)\), triangles (\d+) -> (\d+).*lowest (\w+).*of the game (\w+)',l)
            if m: S.append((h.split(' list ')[0]+' '+h.split(' list ')[1][:12],)+m.groups())
    print(f,dict(tot)); print('   messages:',dict(bad)); seen=set()
    for s in S:
        if s[1:] not in seen: seen.add(s[1:]); print('   ',*s)
