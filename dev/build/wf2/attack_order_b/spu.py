"""spu.py: exact single precision of the SPU for numpy: numbers are kept as float64 that hold a 24 bit value; tr() cuts to 24 bits (truncation)"""
import numpy as np
def tr(v):
    """float64 -> value cut to 24 bits; v has to be the exact result or cut toward zero"""
    b = np.asarray(v, np.float64).view(np.uint64) & np.uint64(0xffffffffe0000000); return b.view(np.float64)
def tzadd(a, b):
    """a + b rounded to zero in 64 bits"""
    a, b = np.broadcast_arrays(np.asarray(a, np.float64), np.asarray(b, np.float64)); s = a + b; bb = s - a; e = (a - (s - bb)) + (b - bb); k = (e != 0) & ((e < 0) == (s > 0)); u = s.view(np.uint64).copy(); u[k] -= np.uint64(1); return u.view(np.float64)
fa = lambda a, b: tr(tzadd(a, b)); fs = lambda a, b: tr(tzadd(a, -np.asarray(b))); fm = lambda a, b: tr(np.asarray(a, np.float64) * b); fma = lambda a, b, c: tr(tzadd(np.asarray(a, np.float64) * b, c)); fnms = lambda a, b, c: tr(tzadd(c, -(np.asarray(a, np.float64) * b))); fms = lambda a, b, c: tr(tzadd(np.asarray(a, np.float64) * b, -np.asarray(c, np.float64)))
F32 = lambda u: np.frombuffer(np.asarray(u, dtype='>u4').tobytes(), '>f4').astype(np.float64)
U32 = lambda f: np.frombuffer(np.asarray(f, np.float64).astype('>f4').tobytes(), '>u4').astype(np.uint32)
