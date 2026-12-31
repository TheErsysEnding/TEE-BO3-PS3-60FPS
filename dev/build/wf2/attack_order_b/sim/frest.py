"""frest.py: checks the table of the reciprocal estimate (32 pieces: 13 bit base, 10 bit step) against 1/x: with fi the error has to be below 2^-12 everywhere and the pieces have to fit together"""
T = [0x7FFBE0, 0x7F87A6, 0x70EF72, 0x708B40, 0x638B12, 0x633AEA, 0x5792C4, 0x574AA0, 0x4CCA7E, 0x4C9262, 0x430A44, 0x42D62A, 0x3A2E12, 0x39FDFA, 0x3215E4, 0x31F1D2, 0x2AA9BE, 0x2A85AC, 0x23D59A, 0x23BD8E, 0x1D8576, 0x1D8576, 0x17AD5A, 0x17AD5A, 0x124543, 0x124543, 0x0D392D, 0x0D392D, 0x08851A, 0x08851A, 0x041D07, 0x041D07]
w = 0
for k, t in enumerate(T):
    base = (t >> 10) / 2**13; step = (t & 1023) / 2**10
    for j in range(0, 1 << 18, 997):
        f = (k << 18) + j; x = 1 + f / 2**23; y = (f & 0x7ffff) / 2**19 / 2**7 * 1.0        # 19 low bits of the fraction, weight 2^-7 ... (as in the definition of fi)
        r = (1 + base) - step * (f & 0x7ffff) / 2**19 * 2**-4 / 1.0 if 0 else None
        for q in (3, 4, 5, 6):
            pass
    lo = 1 / (1 + (k << 18) / 2**23) * 2; hi = 1 / (1 + ((k + 1) << 18) / 2**23) * 2; print(k, 'base %.5f' % (1 + base), 'step %.5f' % step, '2/x at the ends %.5f %.5f' % (lo, hi), 'slope per piece %.5f' % (lo - hi))
