"""mkpois.py: table for simrun poison=: which registers are alive in front of every instruction of the original program (all others are filled with rubbish before every instruction)"""
from prog import *; sys.path.insert(0,'..'); from lst import image
for k,te in (('phys',0x15940),('coll',0x12b30)):
    p=Prog(image(k),text_end=te).analyse(); b=bytearray()
    for a in range(0x4000,te,4): b+=(p.livein(a)|2).to_bytes(16,'little')
    open('../poison_%s.bin'%k,'wb').write(b)
