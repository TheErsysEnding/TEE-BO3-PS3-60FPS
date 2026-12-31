"""two finished programs, whole pictures, with the option cleanstack (everything below the stack pointer becomes zero after every return): what still differs does not come from left over stack content. clean.py new.elf old.elf"""
import sys, collections; AA = sys.argv[1:]; SRC = open('@BO3@/build/wf1/lead/allelf.py', encoding='utf8').read().replace("exec('def machine1' + tail)", "exec(('def machine1' + tail).split('bad = 0')[0])")
for snap in ('r20c', 'fire'):
    sys.argv = ['x', AA[0], snap, 'both', 'old=' + AA[1]]; exec(SRC)
    for who in ('main', 'server'):
        a = machine1(who, '0'); a.option('cleanstack', 1); ra = run(a, who); b = machine1(who, '1'); b.option('cleanstack', 1); rb = run(b, who); M = mem(a); N = mem(b); d = sorted({x & ~3 for x in set(M) | set(N) if (M[x] if x in M else a.read(x, 1)[0]) != (N[x] if x in N else b.read(x, 1)[0])})
        print(snap, who, ra.n, rb.n, len(d), 'words different', ['%x %08x %08x' % (x, a.r32(x), b.r32(x)) for x in d if not (0x10000000 <= x < 0x10010000 or 0x100d0000 <= x < 0x100f0000)][:60], flush=True)
