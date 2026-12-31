import sys, json; sys.path.insert(0, '..')
from elfppc import Elf
T, G = sys.argv[1:3]; e = Elf(T + '/%s.elf' % G); N = {}
for l in open(T + '/%s.nm' % G):
    p = l.split()
    if len(p) == 3: N[p[2]] = int(p[0], 16)
fn = lambda n: N['.' + n]
c = {k: hex(N['g_' + k]) for k in ('modlist', 'pool', 'workers', 'nworkers', 'threads', 'ctrlslot', 'maxfps', 'vsync')}
c['main'] = hex(fn('main')); mc = e.calls[fn('main')]; assert len(mc) == 1; c['maincall'] = hex(mc[0]); s, n = [], {}
for f in ('swap', 'frame', 'work_args', 'work_float', 'work_rec', 'work_jump', 'work_shared'):
    n[hex(fn(f))] = f
    for x in e.calls[fn(f)]:
        r = e.uses_scratch(x, fn(f)); print(f, hex(x), r)
        if not r: s.append(hex(x))
c.update(sites=s, names=n, site_swap=hex(e.calls[fn('swap')][0]), site_main=hex(e.calls[fn('frame')][0]), site_server='0x0')
for k in ('plugin', 'plugin2', 'errfile', 'log1', 'log2', 'okmsg', 'nomsg'): c[k] = json.load(open('../bo3mp107.json'))[k].replace('/dev_hdd0/tmp/tee_bo3_prof.sprx', '/app_home/tee_bo3_prof.sprx').replace('/dev_hdd0/tmp/tee_bo3_prof_r4', '/app_home/tee_bo3_prof_r4')
c['hooks'] = {'wait': {'at': hex(fn('fw_at')), 'old': '0x3960008d', 'ret': hex(fn('fw_loop'))}, 'sleep': {'at': hex(fn('ps_at')), 'old': '0x386003e8', 'ret': hex(fn('ps_ret'))}}
ct = dict(c); c.pop('hooks')
for k in ('plugin', 'plugin2', 'errfile', 'log1', 'log2'): ct[k] = ct[k].replace('_prof', '_test')
json.dump(ct, open(T + '/%s_t.json' % G, 'w'), indent=1)
ca = dict(c); st = lambda n: next(a for a in e.calls if a == N.get('.' + n, -1)); one = lambda n: hex(e.calls[st(n)][0])
ca['cb'] = {'pad': one('cellPadGetData'), 'info': one('cellPadGetInfo2'), 'main': c['site_main'], 'srv': c['site_swap']}
ca['gpu'] = [[hex(x), n] for n in ('draw_i', 'draw_f') for x in e.calls[fn(n)]]; assert len(ca['gpu']) == 2
for k in ('plugin', 'plugin2', 'errfile', 'log1', 'log2'): ca[k] = ca[k].replace('_prof', '_auto')
json.dump(ca, open(T + '/%s_a.json' % G, 'w'), indent=1)
json.dump(c, open(T + '/%s.json' % G, 'w'), indent=1)
