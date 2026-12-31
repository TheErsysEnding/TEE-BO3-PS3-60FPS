"""mkall.py out.json key[:part,part] ... : one config for partlive.py / addparts.py out of the part.json of several folders (build/wf1/<key>/part.json; "scene" = build/live/scene.json, "sound" = build/live/sound.json, or a path).
Switch sets: 0 = nothing, 1 = everything, then for every key two sets: everything but this key (even), only this key (odd). Parts are named key_part. Written to build/live/<out>.json; prints the numbers.
name@path = the group gets this name.
-only=a+b,c  : the same part twice (two agents did the same function): list of parts to leave out"""
import sys, json, os, re; W = '@BO3@/build/wf1/'; L = '@BO3@/build/live/'
def load(key):
    p = {'scene': L + 'scene.json', 'sound': L + 'sound.json'}.get(key) or (key if key.endswith('.json') else W + key + '/part.json'); return json.load(open(p))['parts']
def make(keys, out=(), at='d66000', work='2c96600', name='x'):
    P, G = {}, {}
    for x in keys:
        al, x = x.split('@', 1) if '@' in x else ('', x)                       # name@path.json: own group name
        k, _, o = (x, '', '') if x.endswith('.json') else x.partition(':'); s = os.path.basename(os.path.dirname(k)) if k.endswith('.json') else k; s = os.path.basename(k)[:-5].replace('part_', '') if s in ('part', 'fpload', 'gpu') else s; s = al or s
        for n, p in load(k).items():
            if (o and n not in o.split(',')) or '%s_%s' % (s, n) in out: continue
            P['%s_%s' % (s, n)] = dict(p, defs=p.get('defs') or {}); G.setdefault(s, []).append('%s_%s' % (s, n))
    V = {'0': [], '1': list(P)}; N = {}
    for i, (s, l) in enumerate(G.items()): V[str(2 + 2 * i)] = [n for n in P if n not in l]; V[str(3 + 2 * i)] = l; N[s] = 2 + 2 * i
    D = L + 'src_%s/' % name; os.makedirs(D, exist_ok=True)                    # frozen copies of the sources: the agents go on changing theirs
    H = {}
    for n, p in P.items():
        q = []
        for x in p['files']:
            x = x if ':' in x else '@BO3@/' + x; s = open(x, 'rb').read(); assert b'.include' not in s, x
            for h in re.findall(rb'#include "([^"]+)"', s):                      # own headers are frozen beside the sources (one name = one content)
                h = h.decode(); t = open(os.path.join(os.path.dirname(x), h), 'rb').read(); assert b'#include "' not in t and '/' not in h, (x, h); z = D + h; assert H.setdefault(h, t) == t, ('two headers with this name', h); open(z, 'wb').write(t)
            for h in set(re.findall(rb'\.incbin\s+"([^"]+)"', s)):                 # program files pulled in by the source are frozen too (hint of shadow, 2026-12-31: words of then with programs of today)
                g = h.decode(); g = g if ':' in g else os.path.join('@BO3@', g); z = D + n + '__' + '_'.join(g.replace('\\', '/').split('/')[-2:]); open(z, 'wb').write(open(g, 'rb').read()); s = s.replace(b'"' + h + b'"', b'"' + z.encode() + b'"')
            y = D + n + '__' + os.path.basename(x); open(y, 'wb').write(s); q.append(y)
        p['files'] = q
    return dict(at=at, work=work, final=True, parts=P, variants=V, groups=N)
if __name__ == '__main__':
    A = sys.argv[2:]; o = [n for x in A if x.startswith('out=') for n in x[4:].split(',')]; C = make([x for x in A if '=' not in x], o, name=sys.argv[1]); json.dump(C, open(L + sys.argv[1] + '.json', 'w', newline='\n'), indent=1); print(len(C['parts']), 'parts', C['groups'])
