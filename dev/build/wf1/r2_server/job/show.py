"""show.py "answer of r32 2c9e200 50": ticks per added job of the main thread for every form (text only, talks to nothing)"""
import sys,re
t=' '.join(sys.argv[1:]) or sys.stdin.read(); w=[int(x,16) for x in re.findall(r'\b[0-9a-f]{8}\b',t.split('2c9e200:')[-1].split('02c9e200:')[-1])][:112]
q=[w[i]<<32|w[i+1] for i in range(0,len(w)-1,2)]; N=['old order','order only','order + dcbt','order + store','order + store + overlap','order, queue number last','as 5 + store (free list, type)']
for i in range(len(q)//8):
    s,n,s2,n2=q[8*i:8*i+4]
    if n: print('form %d %-24s %8d jobs, %6.1f ticks = %.3f us each, longer than 50 us: %d (%.1f us each)'%(i,N[i],n,s/n,s/n/79.8,n2,s2/n2/79.8 if n2 else 0))
