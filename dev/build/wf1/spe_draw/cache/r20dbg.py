import sys; sys.path[:0] = ['@BO3@/build/wf1/spe_draw/cache']; from inter import *
sym = json.load(open(H + 'sym.json'))
def tryit(snap, seed, sl, new, second=True):
    try: S, c = go(snap, seed, sl, second, words(False) if new else None, sym if new else None); return 'ok'
    except Exception as e:
        s = str(e); i = s.find('spu:'); print(snap, 'seed', seed, 'NEW' if new else 'OLD', 'second' if second else 'one picture', 'ERROR', s[max(0, i):i + 120].replace('\n', ' '), flush=True); return s
for new in (False, True):
    for sd in (5, 6, 7): r = tryit('r20c', sd, 6000, new)
r = tryit('r20c', 5, 6000, True, False)
