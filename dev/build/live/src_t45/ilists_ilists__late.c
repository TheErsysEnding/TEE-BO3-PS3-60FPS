/* late.c - RSX-timestamp self-switching for own index lists (models/v2).
 * Zero TOC / .rodata accesses: late_set is passed in r3 by late.S; all constants are 32-bit immediates.
 * Uses 8 free main-memory RSX report slots (4 ring slots x 2 timestamps) at rep_end - 400 (7792..7799, strictly below auto.c's 7808..8191).
 * Start timestamp at 3c6160 (after initial RSX state at 3c6158); end timestamp at 3cf788 (end of 3D pass, before 3cdf9c VSync/idle wait).
 *
 * LATEW (64 bytes, 0 at start):
 *   W[0]  rep_base (main-memory report buffer base)
 *   W[1]  last_gpu_us
 *   W[2]  last_frame_us
 *   W[3]  state (0 = lists ON, 8 = lists OFF)
 *   W[4]  last_slack_us
 *   W[5]  streak (consecutive pictures with slack_us >= set[0])
 *   W[6]  slot (0..3)
 *   W[7]  pending (bitmask of slots with submitted start+end timestamps)
 *   W[8]  prev_ts0_hi
 *   W[9]  prev_ts0_lo
 *   W[10] rep_idx_base (rep_end - 400)
 *   W[11] active_slot (bit 31 = start emitted for current frame, bits 0..1 = slot)
 */
typedef unsigned int u32;
typedef unsigned long long u64;

#define W      ((volatile u32 *)(unsigned long)(LATEW))
#define R32(a) (*(const volatile u32 *)(unsigned long)(a))
#define W32(a, v) (*(volatile u32 *)(unsigned long)(a) = (v))

extern u32 late_rep_addr(void);

static inline int emit_ts(u32 rep_idx)
{
    u32 ctx = R32(0x02c7dd80u);
    if (ctx < 0x10000u) return 0;
    u32 cur = R32(ctx + 8u), end = R32(ctx + 4u);
    if (cur < 0x10000u || cur + 8u > end) return 0;
    W32(cur, 0x00041800u);
    W32(cur + 4u, 0x01000000u | (rep_idx << 4));
    W32(ctx + 8u, cur + 8u);
    return 1;
}

void late_on_beg(const volatile u32 *set)
{
    u32 base = W[0], idx_base = W[10], was_off = W[3];
    if (!base) {
        u32 next = R32(0x019874e8u), end = R32(0x019874ecu);
        if (end >= 512u && end <= 0x10000u && next + 400u < end) {
            u32 b = late_rep_addr();
            if (b >= 0x10000u && !(b & 15u) && b < 0xc0000000u) {
                W[0] = base = b;
                W[10] = idx_base = end - 400u;
            }
        }
    }

    if (base) {
        u32 s = W[6] & 3u;
        u32 old = (s + 1u) & 3u;
        if (W[7] & (1u << old)) {
            volatile u64 *r0 = (volatile u64 *)(unsigned long)(base + 16u * (idx_base + 2u * old));
            volatile u64 *r1 = r0 + 2;
            u64 ts0 = *r0, ts1 = *r1;
            if (ts0 && ts1 && ts1 >= ts0) {
                W[7] &= ~(1u << old);
                *r0 = 0;
                *r1 = 0;
                u64 dg = ts1 - ts0;
                u32 gpu_us = (dg >> 32) ? 1000000u : ((u32)dg / 1000u);
                u64 prev = ((u64)W[8] << 32) | (u64)W[9];
                W[8] = (u32)(ts0 >> 32);
                W[9] = (u32)ts0;
                if (prev && ts0 > prev) {
                    u64 df = ts0 - prev;
                    if (!(df >> 32)) {
                        u32 df32 = (u32)df;
                        if (df32 >= 5000000u && df32 <= 200000000u) {
                            u32 frame_us = df32 / 1000u;
                            u32 budget = frame_us > 16667u ? frame_us : 16667u;
                            u32 slack = budget > gpu_us ? (budget - gpu_us) : 0u;
                            W[1] = gpu_us;
                            W[2] = frame_us;
                            W[4] = slack;
                            if (W[3] == 0u) {
                                if (slack >= set[0]) {
                                    u32 st = W[5] + 1u;
                                    if (st >= set[2]) { W[5] = 0u; W[3] = 8u; }
                                    else W[5] = st;
                                } else {
                                    W[5] = 0u;
                                }
                            } else {
                                if (slack < set[1]) {
                                    u32 st = W[5] + 1u;
                                    u32 need = set[3] ? set[3] : 1u;
                                    if (st >= need) { W[5] = 0u; W[3] = 0u; }
                                    else W[5] = st;
                                } else {
                                    W[5] = 0u;
                                }
                            }
                        }
                    }
                }
            }
        }
        *(volatile u64 *)(unsigned long)(base + 16u * (idx_base + 2u * s)) = 0;
        *(volatile u64 *)(unsigned long)(base + 16u * (idx_base + 2u * s + 1u)) = 0;
        if (emit_ts(idx_base + 2u * s))
            W[11] = 0x80000000u | s;
        else
            W[11] = 0u;
    }

    u32 fd = R32(0x01947d00u);
    if (fd >= 0x10000u) {
        u32 pool = R32(fd + 0xca508u);
        if (pool >= 0x30000000u) {
            W32(pool + 0x36f088u, W[3]);
            if (was_off) {
                volatile u64 *nl = (volatile u64 *)(unsigned long)(pool + 0x36f000u);
                u32 i;
                for (i = 0; i < 16u; i++) nl[i] = 0;
            }
        }
    }
}

void late_on_end(void)
{
    u32 act = W[11];
    if (!(act & 0x80000000u) || !W[0]) return;
    W[11] = 0u;
    u32 s = act & 3u;
    if (emit_ts(W[10] + 2u * s + 1u)) {
        W[7] |= (1u << s);
        W[6] = (s + 1u) & 3u;
    }
}
