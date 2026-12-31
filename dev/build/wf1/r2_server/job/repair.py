"""repair.py: the snapshots were read while the game ran: the head of the free list (e464a0) and the queues are older than the nodes,
so the free list seems to have one node and queues hang in the free list.
queues(m): puts it in order, the same way in every machine: the free list gets the long chain of free nodes that stands in the memory (about 2000 nodes), every queue whose first node is shared,
linked further or free gets a node of its own.  Returns a text that says what was done"""
FR = 0xe464a0; Q0 = (0xe467d0, 0xe46790, 0xe46750, 0xe46810, 0xe46850, 0xe46890, 0xe468d0, 0x212b6a0, 0x38f79e50)
def chain(m, x, stop=5000):
    L = []; S = set()
    while x and x not in S and len(L) < stop: L.append(x); S.add(x); x = m.r32(x)
    return L
def starts(m, h, n=400):
    """nodes around node h (steps of 144 bytes) that link to another node and that no other one links to: here a chain can begin whose head was read at another moment"""
    lo = h - 144 * n; T = [a for a in range(lo, h + 144 * n, 144) if getattr(m, 'mapped', lambda a, n: True)(a, 144)]; L = {a: m.r32(a, 3) for a in T}; S = set(T); ok = {a: w[0] for a, w in L.items() if w[0] in S and w[1] < 0x4000000 and w[2] == 0}; return set(ok) - set(ok.values())
def queues(m, room=0xe8000800):
    Q = [q for q in Q0 if m.r32(q + 40) and m.r32(q + 8)]; heads = {q: m.r32(q + 24) for q in Q}; best = max((chain(m, x) for x in {*heads.values(), m.r32(FR), *starts(m, m.r32(0xe467d0 + 24))}), key=len); fl = [a for a in best if a not in heads.values()]; t = []
    if len(best) > 1:                                                     # the free list = this chain without the nodes that belong to queues
        for a, b in zip(fl, fl[1:] + [0]):
            if m.r32(a) != b: m.w32(a, b)
        m.w32(FR, fl[0]); t.append('free list: %d nodes' % len(fl))
    S = set(fl); used = set(); z = 0
    for q in Q:
        h = heads[q]
        if h in S or h in used or m.r32(h) or m.r32(q + 32) != h:
            if h not in S and h not in used and m.r32(q + 32) == h: m.w32(h, 0)            # own node, only its link is from another moment
            else: h = room + 144 * z; z += 1; m.w32(h, 0, 1); m.w32(q + 24, h, 1); m.w32(q + 32, h, 1)
            t.append('queue %x starts empty' % q)
        used.add(h)
    return Q, ', '.join(t)
