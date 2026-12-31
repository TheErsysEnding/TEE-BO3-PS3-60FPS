/* shadow.h - one bit beside every bit of the registers and of the local store: 1 = not known (never written, or target of a transfer nobody has waited for yet).
 * Every instruction carries these bits on; a branch, an address, a transfer command or data sent to main memory that hangs on such a bit is an error. So a run without errors shows that the result
 * depends neither on the contents of the local store or the registers at the start nor on the moment at which any transfer arrives. */
static Q VR[128]; static u8 VLS[0x40000] __attribute__((aligned(64))); static int vb; static u32 vsent;
static inline Q vld(u32 a) { Q q; q.v = _mm_shuffle_epi8(_mm_load_si128((__m128i *)(VLS + (a & 0x3fff0))), BSW); return q; }
static inline void vst(u32 a, Q q) { _mm_store_si128((__m128i *)(VLS + (a & 0x3fff0)), _mm_shuffle_epi8(q.v, BSW)); }
static u32 vfirst(u32 l, u32 n) { u32 i; for (i = l; i < l + n; i++) if (VLS[i]) return i; return ~0u; }
static void vfill(u32 l, u32 n, int v) { memset(VLS + l, v, n); }
static int von(void) { return vb; }
static inline u32 up(u32 x) { return x ? ~((x & -x) - 1) : 0; }                                       /* a sum: everything from the lowest unknown bit on */
static inline u32 all(u32 x) { return x ? ~0u : 0; }
static void need1(u32 pc, u32 v, const char *t) { if (v) err(E_UNDEF, pc, v, 0, t); }
#define a_ VR[d->ra]
#define b_ VR[d->rb]
#define c_ VR[d->rc]
#define t_ VR[d->rt]
static int shadow(Dec *d, u32 pc, Q *o) {                                                              /* 1 = the target register gets *o */
    int i; Q q = {{ 0 }}; u32 x; const __m128i ones = _mm_set1_epi32(-1);
    switch (d->id) {
    case I_nop: case I_lnop: case I_sync: case I_dsync: case I_hbrr: case I_hbra: case I_hbr: case I_stop: case I_stopd: case I_br: case I_bra: return 0;
    case I_il: case I_ilh: case I_ila: case I_ilhu: case I_fsmbi: case I_brsl: case I_brasl: case I_rchcnt: case I_rdch: *o = q; return 1;
    case I_iohl: *o = t_; for (i = 0; i < 4; i++) o->w[i] &= ~(u32)(d->i & 0xffff); return 1;
    case I_lqd: case I_lqx: case I_lqa: case I_lqr: x = d->id == I_lqd ? A.w[0] + 16 * d->i : d->id == I_lqx ? A.w[0] + B.w[0] : d->id == I_lqa ? 4 * d->i : pc + 4 * d->i; if (d->id == I_lqd) need1(pc, a_.w[0] & 0x3fff0, "address of a load"); if (d->id == I_lqx) need1(pc, up(a_.w[0] | b_.w[0]) & 0x3fff0, "address of a load"); *o = vld(x); return 1;
    case I_stqd: case I_stqx: case I_stqa: case I_stqr: x = d->id == I_stqd ? A.w[0] + 16 * d->i : d->id == I_stqx ? A.w[0] + B.w[0] : d->id == I_stqa ? 4 * d->i : pc + 4 * d->i; if (d->id == I_stqd) need1(pc, a_.w[0] & 0x3fff0, "address of a store"); if (d->id == I_stqx) need1(pc, up(a_.w[0] | b_.w[0]) & 0x3fff0, "address of a store"); vst(x, t_); return 0;
    case I_cbd: case I_chd: case I_cwd: case I_cdd: need1(pc, a_.w[0] & 15, "place of an insert"); *o = q; return 1; case I_cbx: case I_chx: case I_cwx: case I_cdx: need1(pc, up(a_.w[0] | b_.w[0]) & 15, "place of an insert"); *o = q; return 1;
    case I_and: q.v = _mm_and_si128(_mm_or_si128(a_.v, b_.v), _mm_and_si128(_mm_or_si128(A.v, a_.v), _mm_or_si128(B.v, b_.v))); break;
    case I_nand: q.v = _mm_and_si128(_mm_or_si128(a_.v, b_.v), _mm_and_si128(_mm_or_si128(A.v, a_.v), _mm_or_si128(B.v, b_.v))); break;
    case I_andc: q.v = _mm_and_si128(_mm_or_si128(a_.v, b_.v), _mm_and_si128(_mm_or_si128(A.v, a_.v), _mm_or_si128(_mm_xor_si128(B.v, ones), b_.v))); break;
    case I_or: case I_nor: q.v = _mm_and_si128(_mm_or_si128(a_.v, b_.v), _mm_and_si128(_mm_or_si128(_mm_xor_si128(A.v, ones), a_.v), _mm_or_si128(_mm_xor_si128(B.v, ones), b_.v))); break;
    case I_orc: q.v = _mm_and_si128(_mm_or_si128(a_.v, b_.v), _mm_and_si128(_mm_or_si128(_mm_xor_si128(A.v, ones), a_.v), _mm_or_si128(B.v, b_.v))); break;
    case I_andi: q.v = _mm_and_si128(a_.v, _mm_set1_epi32(d->i)); break; case I_andhi: q.v = _mm_and_si128(a_.v, _mm_set1_epi16(d->i)); break; case I_andbi: q.v = _mm_and_si128(a_.v, _mm_set1_epi8(d->i)); break;
    case I_ori: q.v = _mm_andnot_si128(_mm_set1_epi32(d->i), a_.v); break; case I_orhi: q.v = _mm_andnot_si128(_mm_set1_epi16(d->i), a_.v); break; case I_orbi: q.v = _mm_andnot_si128(_mm_set1_epi8(d->i), a_.v); break;
    case I_xor: case I_eqv: q.v = _mm_or_si128(a_.v, b_.v); break; case I_xori: case I_xorhi: case I_xorbi: q = a_; break;
    case I_selb: { __m128i dif = _mm_or_si128(_mm_xor_si128(A.v, B.v), _mm_or_si128(a_.v, b_.v)); q.v = _mm_or_si128(_mm_or_si128(_mm_and_si128(C.v, b_.v), _mm_andnot_si128(C.v, a_.v)), _mm_and_si128(c_.v, dif)); break; }
    case I_shufb: for (i = 0; i < 16; i++) { u32 k = C.b[i]; q.b[i] = c_.b[i] ? 255 : k & 128 ? 0 : k & 16 ? b_.b[(k & 15) ^ 3] : a_.b[(k & 15) ^ 3]; } break;
    case I_rotqby: need1(pc, b_.w[0] & 15, "distance"); q.v = _mm_shuffle_epi8(a_.v, ROTL_[B.w[0] & 15]); break; case I_rotqbyi: q.v = _mm_shuffle_epi8(a_.v, ROTL_[d->i & 15]); break; case I_shlqby: need1(pc, b_.w[0] & 31, "distance"); q.v = _mm_shuffle_epi8(a_.v, SHL_[B.w[0] & 31]); break; case I_shlqbyi: q.v = _mm_shuffle_epi8(a_.v, SHL_[d->i & 31]); break;
    case I_rotqmby: need1(pc, b_.w[0] & 31, "distance"); q.v = _mm_shuffle_epi8(a_.v, SHR_[-B.w[0] & 31]); break; case I_rotqmbyi: q.v = _mm_shuffle_epi8(a_.v, SHR_[-d->i & 31]); break;
    case I_shlqbybi: need1(pc, b_.w[0] & 0xf8, "distance"); q.v = _mm_shuffle_epi8(a_.v, SHL_[B.w[0] >> 3 & 31]); break; case I_rotqbybi: need1(pc, b_.w[0] & 0x78, "distance"); q.v = _mm_shuffle_epi8(a_.v, ROTL_[B.w[0] >> 3 & 15]); break; case I_rotqmbybi: need1(pc, b_.w[0] & 0xf8, "distance"); q.v = _mm_shuffle_epi8(a_.v, SHR_[-(B.w[0] >> 3) & 31]); break;
    case I_shlqbi: case I_shlqbii: if (d->id == I_shlqbi) need1(pc, b_.w[0] & 7, "distance"); x = (d->id == I_shlqbi ? B.w[0] : (u32)d->i) & 7; for (i = 0; i < 4; i++) q.w[i] = x ? a_.w[i] << x | (i < 3 ? a_.w[i + 1] >> (32 - x) : 0) : a_.w[i]; break;
    case I_rotqbi: case I_rotqbii: if (d->id == I_rotqbi) need1(pc, b_.w[0] & 7, "distance"); x = (d->id == I_rotqbi ? B.w[0] : (u32)d->i) & 7; for (i = 0; i < 4; i++) q.w[i] = x ? a_.w[i] << x | a_.w[(i + 1) & 3] >> (32 - x) : a_.w[i]; break;
    case I_rotqmbi: case I_rotqmbii: if (d->id == I_rotqmbi) need1(pc, b_.w[0] & 7, "distance"); x = -(d->id == I_rotqmbi ? B.w[0] : (u32)d->i) & 7; for (i = 0; i < 4; i++) q.w[i] = x ? a_.w[i] >> x | (i ? a_.w[i - 1] << (32 - x) : 0) : a_.w[i]; break;
    case I_shl: for (i = 0; i < 4; i++) q.w[i] = b_.w[i] & 63 ? ~0u : (B.w[i] & 63) > 31 ? 0 : a_.w[i] << (B.w[i] & 63); break; case I_shli: for (i = 0; i < 4; i++) q.w[i] = (d->i & 63) > 31 ? 0 : a_.w[i] << (d->i & 63); break;
    case I_rot: for (i = 0; i < 4; i++) q.w[i] = b_.w[i] & 31 ? all(a_.w[i] | 1) : a_.w[i] << (B.w[i] & 31) | a_.w[i] >> (-B.w[i] & 31); break; case I_roti: for (i = 0; i < 4; i++) q.w[i] = a_.w[i] << (d->i & 31) | a_.w[i] >> (-d->i & 31); break;
    case I_rotm: for (i = 0; i < 4; i++) q.w[i] = b_.w[i] & 63 ? ~0u : (-B.w[i] & 63) > 31 ? 0 : a_.w[i] >> (-B.w[i] & 63); break; case I_rotmi: for (i = 0; i < 4; i++) q.w[i] = (-d->i & 63) > 31 ? 0 : a_.w[i] >> (-d->i & 63); break;
    case I_rotma: for (i = 0; i < 4; i++) q.w[i] = b_.w[i] & 63 ? ~0u : (u32)(a_.s[i] >> ((-B.w[i] & 63) > 31 ? 31 : (-B.w[i] & 63))); break; case I_rotmai: for (i = 0; i < 4; i++) q.w[i] = (u32)(a_.s[i] >> ((-d->i & 63) > 31 ? 31 : (-d->i & 63))); break;
    case I_shlhi: for (i = 0; i < 8; i++) q.h[i] = (d->i & 31) > 15 ? 0 : a_.h[i] << (d->i & 31); break; case I_rothmi: for (i = 0; i < 8; i++) q.h[i] = (-d->i & 31) > 15 ? 0 : a_.h[i] >> (-d->i & 31); break; case I_rotmahi: for (i = 0; i < 8; i++) q.h[i] = (short)a_.h[i] >> ((-d->i & 31) > 15 ? 15 : (-d->i & 31)); break; case I_rothi: for (i = 0; i < 8; i++) q.h[i] = a_.h[i] << (d->i & 15) | a_.h[i] >> (-d->i & 15); break;
    case I_shlh: case I_rothm: case I_rotmah: case I_roth: for (i = 0; i < 8; i++) q.h[i] = a_.h[i] | b_.h[i] ? 65535 : 0; break;
    case I_a: case I_sf: for (i = 0; i < 4; i++) q.w[i] = up(a_.w[i] | b_.w[i]); break; case I_ai: case I_sfi: for (i = 0; i < 4; i++) q.w[i] = up(a_.w[i]); break;
    case I_ah: case I_sfh: for (i = 0; i < 8; i++) q.h[i] = up(a_.h[i] | b_.h[i]); break; case I_ahi: case I_sfhi: for (i = 0; i < 8; i++) q.h[i] = up(a_.h[i]); break;
    case I_addx: case I_sfx: for (i = 0; i < 4; i++) q.w[i] = up(a_.w[i] | b_.w[i] | (t_.w[i] & 1)); break; case I_cg: case I_bg: for (i = 0; i < 4; i++) q.w[i] = a_.w[i] | b_.w[i] ? 1 : 0; break; case I_cgx: case I_bgx: for (i = 0; i < 4; i++) q.w[i] = a_.w[i] | b_.w[i] | (t_.w[i] & 1) ? 1 : 0; break;
    case I_ceq: for (i = 0; i < 4; i++) { x = a_.w[i] | b_.w[i]; q.w[i] = x && !((A.w[i] ^ B.w[i]) & ~x) ? ~0u : 0; } break; case I_ceqi: for (i = 0; i < 4; i++) { x = a_.w[i]; q.w[i] = x && !((A.w[i] ^ (u32)d->i) & ~x) ? ~0u : 0; } break;
    case I_ceqh: for (i = 0; i < 8; i++) { x = a_.h[i] | b_.h[i]; q.h[i] = x && !((A.h[i] ^ B.h[i]) & ~x) ? 65535 : 0; } break; case I_ceqhi: for (i = 0; i < 8; i++) { x = a_.h[i]; q.h[i] = x && !((A.h[i] ^ (u16)d->i) & ~x) ? 65535 : 0; } break;
    case I_ceqb: for (i = 0; i < 16; i++) { x = a_.b[i] | b_.b[i]; q.b[i] = x && !((A.b[i] ^ B.b[i]) & ~x) ? 255 : 0; } break; case I_ceqbi: for (i = 0; i < 16; i++) { x = a_.b[i]; q.b[i] = x && !((A.b[i] ^ (u8)d->i) & ~x) ? 255 : 0; } break;
    case I_cgthi: case I_clgthi: for (i = 0; i < 8; i++) q.h[i] = a_.h[i] ? 65535 : 0; break; case I_cgth: case I_clgth: for (i = 0; i < 8; i++) q.h[i] = a_.h[i] | b_.h[i] ? 65535 : 0; break;
    case I_cgtbi: case I_clgtbi: for (i = 0; i < 16; i++) q.b[i] = a_.b[i] ? 255 : 0; break; case I_cgtb: case I_clgtb: case I_avgb: case I_absdb: for (i = 0; i < 16; i++) q.b[i] = a_.b[i] | b_.b[i] ? 255 : 0; break; case I_cntb: for (i = 0; i < 16; i++) q.b[i] = a_.b[i] ? 15 : 0; break;
    case I_cgti: if (d->i == -1 || d->i == 0) { for (i = 0; i < 4; i++) q.w[i] = a_.w[i] >> 31 || (d->i == 0 && a_.w[i] && !(A.w[i] & ~a_.w[i]) ) ? ~0u : 0; break; } /* fall through */ case I_clgti: for (i = 0; i < 4; i++) q.w[i] = all(a_.w[i]); break;
    case I_mpy: case I_mpyu: case I_mpys: for (i = 0; i < 4; i++) q.w[i] = all((a_.w[i] | b_.w[i]) & 0xffff); break; case I_mpyi: case I_mpyui: for (i = 0; i < 4; i++) q.w[i] = all(a_.w[i] & 0xffff); break; case I_mpyh: for (i = 0; i < 4; i++) q.w[i] = (a_.w[i] >> 16) | (b_.w[i] & 0xffff) ? 0xffff0000u : 0; break;
    case I_mpya: for (i = 0; i < 4; i++) q.w[i] = all(((a_.w[i] | b_.w[i]) & 0xffff) | c_.w[i]); break; case I_mpyhh: case I_mpyhhu: for (i = 0; i < 4; i++) q.w[i] = all((a_.w[i] | b_.w[i]) >> 16); break; case I_mpyhha: case I_mpyhhau: for (i = 0; i < 4; i++) q.w[i] = all((a_.w[i] | b_.w[i]) >> 16 | t_.w[i]); break;
    case I_xsbh: for (i = 0; i < 8; i++) q.h[i] = (short)(signed char)a_.h[i]; break; case I_xshw: for (i = 0; i < 4; i++) q.w[i] = (s32)(short)a_.w[i]; break; case I_xswd: q.w[1] = a_.w[1]; q.w[3] = a_.w[3]; q.w[0] = a_.w[1] >> 31 ? ~0u : 0; q.w[2] = a_.w[3] >> 31 ? ~0u : 0; break;
    case I_fsm: for (i = 0; i < 4; i++) q.w[i] = a_.w[0] >> (3 - i) & 1 ? ~0u : 0; break; case I_fsmh: for (i = 0; i < 8; i++) q.h[i ^ 1] = a_.w[0] >> (7 - i) & 1 ? 65535 : 0; break; case I_fsmb: for (i = 0; i < 16; i++) q.b[i ^ 3] = a_.w[0] >> (15 - i) & 1 ? 255 : 0; break;
    case I_gb: for (i = 0; i < 4; i++) q.w[0] |= (a_.w[i] & 1) << (3 - i); break; case I_gbh: for (i = 0; i < 8; i++) q.w[0] |= (u32)(a_.h[i ^ 1] & 1) << (7 - i); break; case I_gbb: for (i = 0; i < 16; i++) q.w[0] |= (u32)(a_.b[i ^ 3] & 1) << (15 - i); break;
    case I_orx: x = a_.w[0] | a_.w[1] | a_.w[2] | a_.w[3]; { u32 k = (A.w[0] & ~a_.w[0]) | (A.w[1] & ~a_.w[1]) | (A.w[2] & ~a_.w[2]) | (A.w[3] & ~a_.w[3]); q.w[0] = x & ~k; } break;
    case I_fma: case I_fms: case I_fnms: for (i = 0; i < 4; i++) q.w[i] = all(a_.w[i] | b_.w[i] | c_.w[i]); break;
    case I_clz: case I_frest: case I_frsqest: case I_csflt: case I_cuflt: case I_cflts: case I_cfltu: for (i = 0; i < 4; i++) q.w[i] = all(a_.w[i]); break;
    case I_brz: case I_brnz: case I_biz: case I_binz: if (t_.w[0] && !(T.w[0] & ~t_.w[0])) need1(pc, t_.w[0], "branch"); return 0; case I_brhz: case I_brhnz: case I_bihz: case I_bihnz: if (t_.w[0] & 0xffff && !(T.w[0] & ~t_.w[0] & 0xffff)) need1(pc, t_.w[0], "branch"); return 0;
    case I_bi: need1(pc, a_.w[0] & 0x3fffc, "target of a jump"); return 0; case I_bisl: need1(pc, a_.w[0] & 0x3fffc, "target of a call"); *o = q; return 1;
    case I_wrch: if (d->ra >= 16 && d->ra <= 23) need1(pc, t_.w[0], "transfer command"); return 0;
    case I_heqi: need1(pc, a_.w[0], "stop condition"); return 0;
    default: for (i = 0; i < 4; i++) q.w[i] = all(a_.w[i] | b_.w[i]); }                                   /* everything else word by word (sums of numbers, comparisons) */
    *o = q; return 1; }
#undef a_
#undef b_
#undef c_
#undef t_
