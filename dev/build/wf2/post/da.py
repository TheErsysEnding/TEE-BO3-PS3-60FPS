"""plain disassembly one per line, with register save/restore: dis.py from to ..."""
import sys; A = [int(x, 16) for x in sys.argv[1:]]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src')
import d
def start(a):
    while not d.line(a).startswith('stdu'): a -= 4
    return a
def show(a, b):
    L = ['%x %s' % (x, l) for x, l in d.rng(a, b) if l and l != 'nop' and not ('(r1)' in l and l.startswith(('std ', 'ld ')) and l.split()[1][:3] in ('r14', 'r15', 'r16', 'r17', 'r18', 'r19', 'r20', 'r21', 'r22', 'r23', 'r24', 'r25', 'r26', 'r27', 'r28', 'r29', 'r30', 'r31', 'r2,', 'r0,'))]
    for i in range(0, len(L), 4): print(''.join('%-46s' % l for l in L[i:i + 4]).rstrip())
if __name__ == '__main__':
    for a, b in zip(A[::2], A[1::2]): print('== %x' % a); show(a, b)
