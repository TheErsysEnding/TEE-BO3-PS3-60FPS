"""t_late.py [elf]: RSX-timestamp late.S + late.c built with the real Windows ppu-lv2-gcc toolchain (partlive.build) and verified in ppcrun over r20c and fire."""
import sys, os, random, struct; os.environ.setdefault('BUILD', 'bo3zmt36s'); sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src']; import ppcrun, partlive
ELF = sys.argv[1] if len(sys.argv) > 1 else ppcrun.BASE
W = 0x2c9e680; AT = 0xdcf000; BL = (0x1997400, 0x1a8ac80); REP = 0x39d00000; CTX = 0x3a00000; FIFO = 0x3a01000
bad = N = 0; seen = {}

code, s = partlive.build('t_late', ['build/wf2/models/v2/late/late.S', 'build/wf2/models/v2/late/late.c'], {'LATEW': W}, AT)
print('built late.S + late.c:', len(code), 'bytes, syms:', {k: hex(v) for k, v in s.items() if 'late' in k})

for snap in ('r20c', 'fire'):
    m = ppcrun.Machine(ELF, snap='@BO3@/logs/snap/' + snap); m.quiet()
    m.map(CTX, 0x10000); m.map(REP, 0x40000); m.map(AT, (len(code) + 0xfff) & ~0xfff)
    m.write(AT, code); m.symbols({k: v for k, v in s.items() if AT <= v < AT + len(code)}, True)
    m.hook(0x9083d0, ret=0); m.hook(0x90853c, ret=0); m.hook(0x908af4, ret=0)
    for h in (0x3e5660, 0x3f3cf8, 0x3e5760, 0x421594, 0x3e57f0): m.hook(h, ret=0)
    m.hook(0xa39d14, ret=0); m.hook(0xa39eb4, ret=REP); m.hook(0xa3a094, ret=CTX + 0x800)
    m.hook(0x3dcfd4, ret=0); m.hook(0x3e130c, ret=0); m.hook(0x421678, ret=0); m.hook(0x3e52b8, ret=0)
    m.hook(0x3c5ec4, ret=0); m.hook(0x621bd0, ret=0); m.hook(0x3fea3c, ret=0)
    POOL = {b: m.r32(b + 0xca508) for b in BL}
    m.w32(0x02c7dd80, CTX); m.w32(CTX + 0, FIFO); m.w32(CTX + 4, FIFO + 0x4000); m.w32(CTX + 8, FIFO)
    m.write(W, bytes(64))
    assert m.r32(0x3c6160) == 0x48016e75 and m.r32(0x3cdf9c) == 0xf821ff41
    m.w32(0x3c6160, 0x48000001 | ((s['late_beg'] - 0x3c6160) & 0x3fffffc))
    m.w32(0x3cdf9c, 0x48000000 | ((s['late_end'] - 0x3cdf9c) & 0x3fffffc))
    m.keep()

    # Part 1: Verify full 3c6024 -> late_end emits exact RSX timestamps and preserves TOC/ABI
    for b in BL:
        m.reset(); m.w32(0x1947d00, b); m.w32(CTX + 8, FIFO); m.w32(POOL[b] + 0x36f088, 0x55)
        r1 = m.call(0x3c6024, b)
        p1 = m.r32(CTX + 8)
        idx_base = m.r32(0x19874ec) - 400
        w0, w1 = m.r32(p1 - 8), m.r32(p1 - 4)
        ok = (not r1.abi and m.r32(W) == REP and m.r32(W + 40) == idx_base and w0 == 0x00041800 and w1 == (0x01000000 | (idx_base << 4)) and m.r32(POOL[b] + 0x36f088) == 0)
        N += 1; bad += not ok
        if not ok: print('WRONG beg', snap, hex(b), r1.abi, hex(m.r32(W)), hex(w0), hex(w1))
        p_before = m.r32(CTX + 8)
        m.w32(CTX + 0x770, CTX + 0x1000)
        r2 = m.call(0x3cdf9c, CTX, 0)
        p2 = m.r32(CTX + 8)
        e0, e1 = m.r32(p2 - 8), m.r32(p2 - 4)
        ok2 = (not r2.abi and p2 == p_before + 8 and e0 == 0x00041800 and e1 == (0x01000000 | ((idx_base + 1) << 4)) and m.r32(W + 24) == 1 and m.r32(W + 28) == 1)
        N += 1; bad += not ok2
        if not ok2: print('WRONG end', snap, hex(b), r2.abi, hex(e0), hex(e1), m.r32(W + 24), m.r32(W + 28))
        seen[snap] = 'beg %d insns, end %d insns' % (r1.n, r2.n)

    # Part 2: Reference model over 3044 simulated frames across all regimes
    random.seed(7)
    m.reset(); m.write(W, bytes(64)); m.write(REP, bytes(0x40000))
    idx_base = m.r32(0x19874ec) - 400
    state = 0; streak = 0; slot = 0; pend = 0; prev_ts0 = 0
    lim = [4400, 3950, 4, 4]; t_ns = 10_000_000_000
    slot_ts = [(0, 0)] * 4
    off_cnt = 0; gpu_bound_on = 0; cpu_bound_off = 0; vsync_calm_off = 0; spike_on = 0; fire700_off = 0
    for i in range(3044):
        if i < 60:          # 500/650 GPU-bound (3D = 14.8 ms -> slack 3.7 ms)
            frame_us, gpu_us = 18500, 14800
        elif i < 120:       # clip 1 8 8 / 700/850 CPU-bound (3D = 10.0 ms -> slack 7.0 ms)
            frame_us, gpu_us = 17000, 10000
        elif i < 180:       # 60 FPS VSync-capped calm with headroom (3D = 10.5 ms -> slack 6.2 ms)
            frame_us, gpu_us = 16667, 10500
        elif i < 240:       # Sudden GPU spike (3D = 14.5 ms -> slack 3.5 ms)
            frame_us, gpu_us = 18000, 14500
        elif i < 300:       # 700/850 Dauerfeuer (3D = 11.2 ms -> slack 6.6 ms; single jitter frame at 275!)
            frame_us, gpu_us = (17800, 14200) if i == 275 else (17800, 11200)
        else:
            if i % 300 == 0:
                lim = random.choice([[4400, 3950, 4, 4], [4400, 3950, 4, 4], [0xffffffff, 3950, 4, 4], [4300, 3500, 4, 1], [5200, 4400, 1, 3]])
                for j, v in enumerate(lim): m.w32(s['late_set'] + 4 * j, v)
            frame_us = random.choice([16667, 17000, 17800, 19500, 22000, 33333, 250000])
            gpu_us = random.choice([6000, 9500, 11500, 13000, 14000, 16000, 18000])
            if gpu_us > frame_us: gpu_us = frame_us

        b = BL[i & 1]; nl = POOL[b] + 0x36f000
        m.w32(0x1947d00, b); m.w32(CTX + 8, FIFO); m.w32(POOL[b] + 0x36f088, 0x77)
        m.write(nl, bytes(range(1, 129)))

        was_off = state
        r = m.call(s['.late_on_beg'], s['late_set'])
        assert not r.abi, r.abi

        old = (slot + 1) & 3
        if pend & (1 << old):
            ts0, ts1 = slot_ts[old]
            pend &= ~(1 << old)
            if ts0 and ts1 and ts1 >= ts0:
                g_us = min(1000000, (ts1 - ts0) // 1000)
                if prev_ts0 and ts0 > prev_ts0:
                    df = ts0 - prev_ts0
                    if 5_000_000 <= df <= 200_000_000:
                        f_us = df // 1000
                        bud = max(f_us, 16667)
                        sl = max(0, bud - g_us)
                        if state == 0:
                            if sl >= lim[0]:
                                streak += 1
                                if streak >= lim[2]: streak, state = 0, 8
                            else: streak = 0
                        else:
                            if sl < lim[1]:
                                streak += 1
                                if streak >= (lim[3] or 1): streak, state = 0, 0
                            else: streak = 0
                prev_ts0 = ts0

        got_st = m.r32(W + 12); got_fl = m.r32(POOL[b] + 0x36f088)
        got_nl = m.read(nl, 128)
        ok = (got_st == state and got_fl == state and got_nl == (bytes(128) if was_off else bytes(range(1, 129))))
        N += 1; bad += not ok
        if not ok and bad < 5:
            print('WRONG step', snap, i, 'got_st', got_st, 'want', state, 'fl', got_fl, 'was_off', was_off)

        r = m.call(s['.late_on_end'])
        assert not r.abi, r.abi
        ts0_now = t_ns; ts1_now = t_ns + gpu_us * 1000
        slot_ts[slot] = (ts0_now, ts1_now)
        r_off = REP + 16 * (idx_base + 2 * slot)
        m.write(r_off, struct.pack('>Q', ts0_now))
        m.write(r_off + 16, struct.pack('>Q', ts1_now))
        pend |= (1 << slot); slot = (slot + 1) & 3
        t_ns += frame_us * 1000
        off_cnt += (state == 8)
        if 20 <= i < 60 and state == 0: gpu_bound_on += 1
        if 80 <= i < 120 and state == 8: cpu_bound_off += 1
        if 140 <= i < 180 and state == 8: vsync_calm_off += 1
        if 200 <= i < 240 and state == 0: spike_on += 1
        if 260 <= i < 300 and state == 8: fire700_off += 1

    assert gpu_bound_on == 40 and cpu_bound_off == 40 and vsync_calm_off == 40 and spike_on == 40 and fire700_off == 40, (snap, gpu_bound_on, cpu_bound_off, vsync_calm_off, spike_on, fire700_off)
    print(snap, seen[snap], '| 3044 frames, off:', off_cnt, '| 500-GPU ON 40/40, clip OFF 40/40, 60fps OFF 40/40, spike ON 40/40, 700-fire OFF 40/40')
    del m

print('cases', N, 'wrong', bad)
