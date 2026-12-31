"""stepz.py scene rounds what ... [stay] [now]: build/wf2/mem/stepts.py (of the agent mem) with step 23 (the copy of the depth picture) in the table as well; everything else is the same, also the amount of data per question.
Only for the leading session (it talks to the console)."""
import sys
P = '@BO3@/build/wf2/mem/stepts.py'; s = open(P, encoding='utf8').read()
a = 'RNG = [(8, 12), (31, 1), (36, 1), (45, 2)]'; assert s.count(a) == 1; s = s.replace(a, 'RNG = [(8, 12), (23, 1), (31, 1), (36, 1), (45, 1)]')
a = "31: 'TRANS'"; assert s.count(a) == 1; s = s.replace(a, "23: 'Tiefenkopie', 31: 'TRANS'")
exec(compile(s, P, 'exec'))
