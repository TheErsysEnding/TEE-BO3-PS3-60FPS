"""mktab2.py: tables for late2.c: tab2.h = one byte per command register like in mktab.py (0 out, 1 = 1efc, 2 = 1e9c, 3 = b80, 4 = state, 5 = 1e98, from 6 on 5 + plain registers that follow) and the list of the jump targets"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem/flat/spe')
import mktab
N={0:'O',1:'C',2:'E',3:'P',4:'S',5:'I'}
h=[('&&h_draw' if 4*x==0x1714 else '&&h_zero' if x==0 else '&&h_place' if t==2 else '&&h_const' if t==1 else '&&h_prog' if t==3 else '&&h_state' if t==4 else '&&h_cond' if t==5 else '&&h_out' if t==0 else '&&h_plain') for x,t in enumerate(mktab.T)]
open('@BO3@/build/wf2/mem/flat/late/tab2.h','w',newline='\n').write('static const u8 tab[2048] __attribute__((aligned(16))) = { '+','.join(map(str,mktab.T))+' };\n')
open('@BO3@/build/wf2/mem/flat/late/jump2.h','w',newline='\n').write(','.join(h)+'\n')
