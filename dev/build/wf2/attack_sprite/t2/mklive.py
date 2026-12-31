"""mklive.py elf [at] [work]: part file for a LIVE test of the second form over a build that already contains the first form: old words = the words of that build (partlive.py checks them)"""
import sys, json, struct; A = sys.argv[1:]; D = '@BO3@/build/wf2/mem/trim2/part/'; E = open(A[0], 'rb').read(); J = json.load(open(D + 'part.json')); J['at'] = A[1] if len(A) > 1 else 'd90000'; J['work'] = A[2] if len(A) > 2 else '2c9e100'
S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(struct.unpack_from('>H', E, 56)[0])]
def word(a):
    for t, fl, o, v, p, fs, ms, al in S:
        if t == 1 and v <= a < v + fs: return struct.unpack_from('>I', E, o + a - v)[0]
P = J['parts']['trimtab']['places']; first = json.load(open('@BO3@/build/wf2/mem/trim/part/part.json'))['parts']['trimtab']['places']; F = {int(a, 16): n for a, o, n in first}; have = {int(a, 16) for a, o, n in P}
# words the first form changed and the second does not (they must become the game's again)
P += [[a, n, o] for a, o, n in first if int(a, 16) not in have]
n = 0
for p in P:
    a = int(p[0], 16); w = word(a); f = F.get(a); assert f is None or f.startswith('bl') or int(f, 16) == w, 'at %x the build does not have the first form (%08x)' % (a, w); n += '%08x' % w != p[1]; p[1] = '%08x' % w
J['note'] += ' LIVE over a build with the first form.'; open(D + 'live.json', 'w', newline='\n').write(json.dumps(J, indent=1).replace('[\n     "', '["').replace('",\n     "', '", "').replace('"\n    ]', '"]')); print(len(P), 'places,', n, 'old words are not the game\'s; only in the first form:', len(P) - len(have))
