"""agentlive.py key[:part,part] ... [out=name] : makes a config for partlive.py out of the part.json of the agents (build/wf1/<key>/part.json), with addresses of its own for every key, so that all of them can lie in the running game together.
Every part gets its own on/off word set:  variant numbers are counted from first= (default 10): even = off, odd = on; printed at the end.  -> build/live/<out>.json"""
import sys, json, os; A = sys.argv[1:]; W = '@BO3@/build/wf1/'
ROOM = {'leaf_mem': (0xd20000, 0x2c97000), 'leaf_trace': (0xd24000, 0x2c97200), 'leaf_draw': (0xd28000, 0x2c97400), 'leaf_fig': (0xd2c000, 0x2c97600), 'leaf_sys': (0xd30000, 0x2c97800), 'leaf_hud': (0xd34000, 0x2c97a00), 'leaf_srv': (0xd38000, 0x2c97c00),
        'script': (0xd44000, 0x2c98c00), 'server': (0xd48000, 0x2c99000), 'move': (0xd50000, 0x2c99400), 'fire': (0xd58000, 0x2c9a600), 'render': (0xd60000, 0x2c9a000), 'heat': (0xd66000, 0x2c9a400)}
def config(key, only, first=10, src=None):
    J = json.load(open(src or W + key + '/part.json')); P = {n: p for n, p in J['parts'].items() if not only or n in only}; at, wk = ROOM[key]
    V = {}
    for i, n in enumerate(P): V[str(first + 2 * i)] = []; V[str(first + 2 * i + 1)] = [n]
    return dict(at='%x' % at, work='%x' % wk, parts=P, variants=V)
if __name__ == '__main__':
    first = int(next((x[6:] for x in A if x.startswith('first=')), '10'))
    for x in A:
        if '=' in x: continue
        k, _, o = x.partition(':'); C = config(k, o.split(',') if o else None, first); json.dump(C, open('@BO3@/build/live/a_%s.json' % k, 'w', newline='\n'), indent=1); print(k, {v: n for v, n in C['variants'].items() if n}, 'at', C['at'], 'work', C['work']); first += 2 * len(C['parts'])
