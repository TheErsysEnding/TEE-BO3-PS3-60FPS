"""finskin.py r20|fire : chain/whole.py with the bone job out of the complete test build (part/patchtest.py; it finds the culling program through the branch word), the drawing job as in the part"""
import sys, os; Z = '@BO3@/build/wf2/attack_order_b/chain/'; sys.path.insert(0, Z); os.chdir(Z); name = sys.argv[1]; sys.argv = ['x', name]; import litjob, skinjob; os.environ['FINAL'] = '1'; sys.argv = [Z + 'whole.py', name]
exec(compile(open(Z + 'whole.py', encoding='utf8').read(), Z + 'whole.py', 'exec'), {'__name__': '__main__'})
