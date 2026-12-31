exec(open('@BO3@/build/wf1/r2_waitdraw/t/tall.py').read().split("for a in (0x43ea24")[0])
for nm, a, img in (('fx_update_portalled?', 0x2cc34d8, 0x2cb0000), ('', 0x2cf32d0, 0), ('', 0x2cda720, 0), ('', 0x2d0b9f0, 0)):
    x = rd(E['zm_t36s.elf'], a - 0x14000, 0x28000) or b''; y = rd(E['zm_talls.elf'], a - 0x14000, 0x28000) or b''; n = min(len(x), len(y)); d = [i - 0x14000 for i in range(0, n, 4) if x[i:i + 4] != y[i:i + 4]]; R = []
    for i in d:
        if R and i - R[-1][1] <= 16: R[-1][1] = i
        else: R.append([i, i])
    print('%x' % a, 'compared', hex(n), 'differs at offsets relative to the function start:', ' '.join('%x..%x' % (p, q) for p, q in R)[:1500])
