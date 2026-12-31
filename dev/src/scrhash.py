"""Script name hash of BO3 PS3 (FNV-1a with its own start value) and lookup in the built-in tables."""
import pickle
def h(s, v=0xe5770569):
    for c in s.lower().encode(): v = ((c ^ v) * 0x1000193) & 0xffffffff
    return (v * 0x1000193) & 0xffffffff
def table():
    T, _ = pickle.load(open('@BO3@/build/scr.pkl', 'rb')); return {y[0]: (f,) + y[1:] for f, v in T.items() for y in v}
