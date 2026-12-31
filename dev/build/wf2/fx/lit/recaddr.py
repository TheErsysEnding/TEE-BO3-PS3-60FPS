import sys; sys.argv = ['x', 'fire']; exec(open('t_marks.py', encoding='utf8').read().split("AD = {}")[0])
for nm, x in (('original', XA), ('marks', XB)):
    L = [(a, len(d), d[6], d[7], x.puts[i + 1]) for i, (a, d) in enumerate(x.puts) if len(d) == 16 and d[0] == 0xca]; print(nm, len(L), ['%x+%x:%d,%d next %x+%x' % (a, n, c, f, y[0], len(y[1])) for a, n, c, f, y in L[:6]], '...', ['%x' % l[0] for l in L[-2:]])
    C = collections.Counter('%x' % (a >> 20) for a, d in x.puts); print(dict(C))
