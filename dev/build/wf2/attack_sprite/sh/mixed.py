"""mixed.py [fire|r20]: moments of switching: an SPE still holds the old program (the job kernel does not load it again) or the main program is still the old one.
(1) old loop of the game + surfaces with marks (byte 15), (2) new loop + surfaces of the game's own job (byte 15 = 0): both must draw exactly the triangles, materials and numbers of the game (marks of the material)"""
import sys; s = open('@BO3@/build/wf2/attack_sprite/sh/mklist.py', encoding='utf8').read(); s = s[:s.index("for name, new, sw in")]; exec(compile(s, 'mk', 'exec')); run0 = g['run']; sf = g['surfaces']
def flat(D): return [(first + 6 * i, mat, tuple(sorted(c.items()))) for tri, first, mat, c in D for i in range(tri)]
ref = flat(run0(0)[4])
g['surfaces'] = lambda m, v: sf(m, 'new'); a = run0(0)[4]; print(sn, '(1) old loop, surfaces with marks: %d draws, the same triangles and numbers as the game: %s' % (len(a), flat(a) == ref))
g['surfaces'] = lambda m, v: sf(m, 'old'); b = run0(1, 0)[4]; print(sn, '(2) new loop, surfaces without marks: %d draws, the same triangles and numbers as the game: %s' % (len(b), flat(b) == ref))
