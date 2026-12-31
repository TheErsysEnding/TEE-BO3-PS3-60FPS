"""nocond.py: run B without any condition of the game: which pixels change, and where"""
import sys; sys.argv = ['x']; exec(open('@BO3@/build/wf2/attack_cond/final.py', encoding='utf8').read().split("for rec in ('frame2'")[0])
for rec in ('frame2', 'frame3'):
    t = sim(rec, '-two', '-nocond', '-statb', '@BO3_WSL@/build/wf2/attack_cond/out/%s_nc' % rec); print(rec, '\n'.join(l for l in t.split('\n') if 'RESULT' in l or 'differ' in l or 'step ' in l)[:1500]); S = st(rec + '_nc'); n = st(rec + '_n')
    L = [(k, S[k]['visible'], S[k]['written'], S[k]['unchanged'], S[k]['final'], S[k]['fpshape']) for k in S if k[0] in (16, 17, 18, 19) and n[k]['skipped'] == 1 and S[k]['visible']]; print('   draws that the game leaves out and that have visible pixels without the condition (draw, visible, written, unchanged, final, program):', L)
