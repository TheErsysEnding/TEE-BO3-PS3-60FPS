"""fxgen7.py: fxgen.py with one more mark in the constant 'desaturation': w = 1: no corner of the draw asks for a soft edge (fade distance 0), so the depth of the scene need not be read.
The mark makes the factor of the soft edge 0, the shortener of version 19 then finds 'edge = 1' and throws the depth reading and all of the edge calculation away."""
import sys; sys.path.insert(0,'@BO3@/build/wf2/fx')
import fxgen; from asm import asm; ROLE=fxgen.ROLE; BASE=fxgen.text; GUARD=fxgen.GUARD
def text(name,*a,**k):
    r=ROLE[name]; n='c%d'%r.index('n'); d='c%d'%r.index('d'); L=BASE(name,*a,**k).split('\n'); P='MOV R3.w, %s.x'%n in L
    q='MAD R3.w, %s.x, -R7.w, %s.x'%(n,n); i=1+max(j for j,x in enumerate(L) if x.startswith('MOV R7'+'') and j<2); L.insert(i,q)
    if P: L.remove('MOV R3.w, %s.x'%n)
    else:
        e='c%d'%r.index('e'); L.remove('MOV R1, %s'%n); L.remove('MOV R3.w, R1.x'); L[L.index('MOV R3, {1}.x')]='MOV R3.xyz, {1}.x'
        if 'MOV R3, %s'%e in L[:L.index('MOV R3.xyz, {1}.x')]: L[L.index('MOV R3, %s'%e)]='MOV R3.xyz, %s'%e
    return '\n'.join(L)
