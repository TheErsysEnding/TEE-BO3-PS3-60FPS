import sys; QQ = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
CR = collections.defaultdict(list)
for f, S in SITES.items():
    for a, t in S: CR[t].append((a, f))
for x in QQ:
    if x.endswith(".py"): continue
    print(x, " ".join("%x(%x)" % q for q in sorted(CR.get(int(x, 16), []))[:24]))
