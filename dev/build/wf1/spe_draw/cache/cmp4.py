"""cmp4.py snap [modes=0,7] [seeds=1] [with=shcopy]: all four drawing programs with the memory of lines at once (and the copy loop), whole picture, all jobs; main memory and chip memory at the end against the old programs under the same mode"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from cmpall import *
H = '@BO3@/build/wf1/spe_draw/cache/'; P4 = ('r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model')
def words(shcopy=True, progs=P4, groups=('code', 'hook', 'read')):
    W = {p: {int(a, 16): int(v[1], 16) for a, v in json.load(open(H + p + '.json')).items() if v[2] in groups} for p in progs}
    if shcopy: W['r_shaderpatch_ps3'] = {int(k, 16): int(v[1] if isinstance(v, list) else v, 16) for k, v in json.load(open(D + 'shpatch/copy_words.json')).items()}
    return W
SKIP = [(0x41000000, 0x41010000)] + [(a, a + n) for a, n in IMG.values()]
def T(L): return 'EQUAL' if not L else 'DIFFERENT %d words %s' % (len(L), ['%x..%x' % (a, b) for a, b, _ in groups(L)[:9]])
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); W = words(O.get('with', 'shcopy') == 'shcopy'); md = [int(x) for x in O.get('modes', '0,7').split(',')]
    M0, s0 = one(A[0]); print(A[0], 'old, normal   :', show(s0), 'changed bytes', sum(len(x) for x in M0.values()), flush=True)
    for mo in md:
        for sd in range(1, int(O.get('seeds', 1)) + 1):
            if mo: M1, s1 = one(A[0], None, mo, sd)
            else: M1 = M0
            M, s = one(A[0], W, mo, sd); print('%s mode %d seed %d: NEW - old: %s | %s' % (A[0], mo, sd, T(differ(M1, M, SKIP)), show(s)), flush=True)
            if not mo: break
