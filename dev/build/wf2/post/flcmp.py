"""flcmp.py: start programs of the other agent's search: measured units against the passes of my model (which is it: units = cycles or half cycles?)"""
import sys, pickle; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src', '@BO3@/build/wf2/fpload']
class U(pickle.Unpickler):
    def find_class(s, m, n):
        try: return super().find_class(m, n)
        except Exception: return type(n, (), {'__init__': lambda s, *a: None})
d = U(open('@BO3@/build/wf2/fpload/res/starts_start_seeds.pkl', 'rb')).load(); print(type(d), (list(d.keys()) if isinstance(d, dict) else len(d)))
x = d if not isinstance(d, dict) else list(d.items())
for y in x[:4]: print(repr(y)[:400])
