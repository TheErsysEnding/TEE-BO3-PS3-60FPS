"""known.py: does the list of fx3bet.py (marks per draw) know the programs that are in the newest build (mine of 23:15)?"""
import sys,json; sys.argv=['x']
from lib import *; import fx2gen
def fnv(b):
    h=0xcbf29ce484222325
    for x in b: h=(h^x)*0x100000001b3&0xffffffffffffffff
    return h
H=json.load(open('@BO3@/build/wf2/fx/pd/x/thash.json')); print(len(H),'known')
for n in ROLE:
    p,c=fx2gen.assemble(n); m=bytearray(p)
    for P in c.values():
        for q in P: m[16*q:16*q+16]=bytes(16)
    k='%016x'%fnv(bytes(m)); print(n,k,'known' if k in H else 'NOT KNOWN')
