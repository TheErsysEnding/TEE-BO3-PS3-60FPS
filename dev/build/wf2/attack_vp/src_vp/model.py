"""exact time model of the vertex unit of the RSX, measured on the console with vpbench.py abst,kost (2026-12-30 21:35): every instruction 1 cycle; the result of MUL MOV MAX SLT SSG (alone in its instruction) can be read by the
very next instruction; every other result (MAD ADD DP3 DPH DP4 FRC RCP RSQ EX2 LG2 SIN, address register, and everything out of an instruction with a vector AND a scalar operation) one instruction later, else 1 cycle is lost; condition code 3 to 4 cycles."""
FAST = {'MUL', 'MOV', 'MAX', 'SLT', 'SSG'}
def lat(x): return 1 if (x.vo in FAST and not x.so) or (x.so is None and x.vo in FAST) else 2
def steps(q, bits=2, LATC=4):
    """(instructions, cycles) of one way through a program (decoded instructions)"""
    t = -1; W = {}; pc = 0; n = 0; A = {}; CC = -99
    while True:
        x = q[pc]; n += 1; r = t + 1
        for k, s in enumerate(x.src):
            if s and s.t == 'R' and s.r in W: r = max(r, W[s.r])
        if x.ix: r = max(r, A.get(x.ix[0], -99))
        if x.test or (x.so == 'BRI' and x.cond != 7): r = max(r, CC)
        if x.test and x.vd is not None and x.vd in W: r = max(r, W[x.vd])
        t = r; L = lat(x)
        if x.vo == 'ARL': A[x.vd or 0] = t + 2
        elif x.vd is not None and x.vo: W[x.vd] = t + L
        if x.sd is not None and x.so: W[x.sd] = t + (2 if x.so != 'MOV' or x.vo else 2)
        if x.ccw: CC = t + LATC
        if x.so == 'BRB' and (bits >> x.bit & 1) == x.bval: pc = x.target
        elif x.so == 'BRI': pc = x.target
        else: pc += 1
        if x.end: return n, t + 1
