"""offline run of the whole setbench.py with stand-ins for every module that could reach the console (console and chip of cmdbench_test.py)"""
import sys, types, runpy; sys.path.insert(0, '@BO3@/build/wf2/mem'); sys.argv = ['x']

import cmdbench_test as C                                   # (prints its own run first)
import cmdbench as B
def mod(n, **k): m = types.ModuleType(n); m.__dict__.update(k); sys.modules[n] = m
class F:
    def quit(s): print('ftp closed')
C.M.clear(); C.M[B.WORD] = B.HOME; C.calls.clear()
mod('remote', send=C.send); mod('ps3', ftp=lambda: F()); mod('ldfile', load=C.load); mod('crowd', total=lambda: 0x1234560)
sys.argv = ['setbench.py', '3', '0', '500']; runpy.run_path('@BO3@/build/wf2/mem/setbench.py', run_name='__main__')
left = {a for a in C.M if a not in range(B.AT, B.AT + 0x80) and C.M[a] and a != B.WORD and a != 0x1234560}; print('memory left behind:', len(left), ' word', hex(C.M[B.WORD]))
