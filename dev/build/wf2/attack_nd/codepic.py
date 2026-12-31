"""where is the table of code pictures read: search (index*4 + base) with base about 5920..5930 in the PPE code"""
from grepdis import grep
for rx in (r'[ ,]59(20|24|28|16|12)(\(r[0-9]+\))?$',r'[ ,]600[048](\(r[0-9]+\))?$',r'[ ,]39(52|56|60)(\(r[0-9]+\))?$',r'[ ,]38(72|76|80)(\(r[0-9]+\))?$'):
    L=grep(rx,0x3a0000,0x480000)+grep(rx,0x900000,0x9a0000)
    print(rx,len(L)); print('   '+' | '.join('%x %s'%x for x in L[:60]))
