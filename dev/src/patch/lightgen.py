"""Makes light_k.S: the inner calculation of the figures' light, laid out by hand for the 32 vector registers (the compiler kept saving half of them)
sh_add(r3 addresses of the light points, r4 factors, r5 number, r6 sums [3 colours][14 x 4 directions], r7 sums of the coefficients [7], r8 table [8][14])"""
A = ['%d' % i for i in range(14)]; F = ['%d' % i for i in range(14, 21)]; C = ['21', '22']; T = ['%d' % i for i in range(23, 31)]; Z = '31'
def kernel():
    o = []; e = o.append
    e(' .align 4\n .globl .sh_add\n.sh_add: stdu 1,-0x100(1)')
    for i in range(12): e(' li 0,%d; stvx %d,1,0' % (0x30 + 16 * i, 20 + i))
    e(' lis 9,shconst@h; ori 9,9,shconst@l; mtctr 5; li 10,16; li 11,32; li 12,48; mr 5,9; vspltisw %s,0' % Z)
    e('1: lwz 9,0(3); addi 3,3,4; li 0,53')
    e(' lvx 0,0,9; lvx 1,10,9; lvx 2,11,9; lvx 3,12,9; lvx 4,9,0; lvsl 5,0,9')
    e(' lvx 6,0,5; lvx 7,10,5; lvx 8,11,5; lvx 9,12,5; lvewx 10,0,4; lvsl 11,0,4; addi 4,4,4')
    for i in range(4): e(' vperm %d,%d,%d,5' % (i, i, i + 1))
    e(' vperm 10,10,10,11')
    for i, f in enumerate(F): e(' vmrg%sh %s,%s,%d' % ('lh'[i % 2 == 0], f, Z, i // 2))
    e(' vspltw 10,10,0')
    for f in F: e(' vcfsx %s,%s,0' % (f, f))
    for x in ('6,9', '7,8', '10,9'):                                 # / 65535, * 32 - 16, * factor
        for f in F: e(' vmaddfp %s,%s,%s' % (f, f, x))
    for i, f in enumerate(F): e(' li 0,%d; lvx %s,7,0' % (16 * i, A[i]))
    for i, f in enumerate(F): e(' vaddfp %s,%s,%s' % (A[i], A[i], f))
    for i, f in enumerate(F): e(' li 0,%d; stvx %s,7,0' % (16 * i, A[i]))
    for ch in range(3):
        sp = lambda c, k: e(' vspltw %s,%s,%d' % (c, F[(3 * k + ch) // 4], (3 * k + ch) % 4))
        e(' mr 9,8'); sp(C[0], 0); sp(C[1], 1); ld = 0; LA = 6; off = ['0', '10', '11', '12']
        def load():
            nonlocal ld
            if ld < 112:
                e(' lvx %s,%s,9' % (T[ld % 8], off[ld % 4])); ld += 1
                if ld % 4 == 0: e(' addi 9,9,64')
        for _ in range(LA): load()
        for i in range(112):
            k, g = divmod(i, 14); c = C[(k + 1) % 2]
            e(' vmaddfp %s,%s,%s,%s' % (A[g], c, T[i % 8], C[0] if k == 0 else A[g])); load()
            if g == 13 and k < 7: pass
            if g == 9 and 0 < k < 7: sp(C[k % 2], k + 2)              # factor of the next row but one register
            if g == 13 and k == 0: sp(C[0], 2)
        for g in range(14): e(' vmaxfp %s,%s,%s' % (A[g], A[g], Z))
        for b in range(0, 14, 4):
            n = min(4, 14 - b)
            for j in range(n): e(' lvx %s,%s,6' % (T[j], off[j]))
            for j in range(n): e(' vaddfp %s,%s,%s' % (T[j], T[j], A[b + j]))
            for j in range(n): e(' stvx %s,%s,6' % (T[j], off[j]))
            e(' addi 6,6,%d' % (16 * n))
    e(' addi 6,6,-672; bdnz 1b')
    for i in range(12): e(' li 0,%d; lvx %d,1,0' % (0x30 + 16 * i, 20 + i))
    e(' addi 1,1,0x100; blr\n .align 4\nshconst: .long 0x37800080,0x37800080,0x37800080,0x37800080, 0x42000000,0x42000000,0x42000000,0x42000000, 0xc1800000,0xc1800000,0xc1800000,0xc1800000, 0x80000000,0x80000000,0x80000000,0x80000000')
    return '\n'.join(o) + '\n'
if __name__ == '__main__': open('@BO3@/src/patch/light_k.S', 'w', newline='\n').write('# made by lightgen.py\n' + kernel())
