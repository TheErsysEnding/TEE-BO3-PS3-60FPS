"""mutate.py: deliberate mistakes in the common filter; each one is built as mut/<name>.c and must be found by my simulator (sim/mut2.sh)"""
import sys
s=open('@BO3@/build/wf2/attack_models_b/filt/filt.c',encoding='utf8').read()
M=[('cmdput','T_OUT + (S_half ^ 1), PUTF); B[2] += n; }','T_OUT + (S_half ^ 1), PUT); B[2] += n; }','commands without fence'),
('noswapwait','S_half ^= 1; S_swp++; done(1 << (T_OUT + S_half));','S_half ^= 1; S_swp++;','output half used again without waiting'),
('noendwait','    done(3 << T_OUT);\n','','no waiting at the end'),
('nolastswap','run(); if (S_oe) swap(1); }','run(); }','last lists are not sent'),
('nocornerwait','if (p->n0) { done(1 << (T_POS + (pw & 7)));','if (p->n0) {','corners used before they are there'),
('noindexwait','done(1 << p->tag); p->seen = 1;','p->seen = 1;','indices used before they are there'),
('nosync','   sync\\n"\n    "1: br     go','   nop\\n"\n    "1: br     go','no sync behind the second load'),
('ringover','if ((int)(nh - spu_extract(v, 0)) > RING) return 0;','if ((int)(nh - spu_extract(v, 0)) > RING + 64) return 0;','window of the corners runs over places in use'),
('ibover','if (pos + len - it > IBS) return 0;','if (pos + len - it > IBS + 512) return 0;','index buffer runs over places in use'),
('nolimit','if (o + n > head[3]) { o = ~0u; break; }','','limit of the command memory not looked at'),
('noretry','if (!(spu_readch(MFC_RdAtomicStat) & 1)) { o += S_pool;','(void)spu_readch(MFC_RdAtomicStat); { o += S_pool;','failed atomic write not repeated'),
('clearshort','u32 k, e = 10 + d->nw, *c = d->c;','u32 k, e = 9 + d->nw, *c = d->c;','empty draw: last word stays'),
('range','r = ((0u - a) & 127) >> 1; if (!r || r >= n) r = 256;\n','r = 256;\n','first range does not end at 128 bytes'),
('off8','d->la = a + z; d->lo = S_o;','d->la = a + z + 8; d->lo = S_o;','list address 8 bytes too far'),
('stack','static COLD u32 grab(u32 n) {','static COLD u32 grab(u32 n) { volatile u32 big[1200]; big[0] = n; big[1199] = n; n = big[0];','4.8 KB on the stack'),
('halfdraw','if (k == e - 2) return; c[7]','if (k == e - 2) return; if (S_swp == 3) return; c[7]','a draw half changed'),
('tag6','done(1 << (T_POS + (pw & 7))); trans','done(1 << (T_POS + (pw & 3))); trans','waits for the wrong group'),
('block','S_base = g; S_oe = g + n;','S_base = g; S_oe = g + n + 256;','a list may run 256 bytes over its block'),
('order','S_h = nh; S_off = off;','S_h = nh; S_off = off ^ (st[6] == 0x4242);','rare wrong window'),
('noput2','while (e & 15) { *(u32 *)e = 0; e += 4; } A[2] = e; n = e - b;','while (e & 15) { e += 4; } A[2] = e; n = e - b;','unknown words behind the piece are sent'),
('keeprest','if (n) { u32','if (n) { u32',''),
('wrongmask','static inline void done(u32 m) { spu_writech(MFC_WrTagMask, m);','static inline void done(u32 m) { if (m != 0x80000) spu_writech(MFC_WrTagMask, m);','mask not written for the command group'),
('atomwait','(void)spu_readch(MFC_RdAtomicStat); q = ((vu *)line)[6]; o = spu_extract(q, 2);','q = ((vu *)line)[6]; o = spu_extract(q, 2); (void)spu_readch(MFC_RdAtomicStat);','counter read before the answer'),
('g_cap','if (S_got + (n >> 14) <= S_cap) {','if (S_got <= S_cap) {','one piece more than the limit'),
('g_own','S_cap = (k == 29 ? 20','S_cap = (k == 28 ? 20','limit of list 29 wrong'),
('g_same','(int)(ROOM - word2(FDS - S_fd + 0xda260)) >> 14','(int)(ROOM - word2(S_fd + 0xda260)) >> 14','looks at the counter of its own picture'),
('g_note','S_pool + NOTE + 4 * k, 4, PUT)','S_pool + NOTE + 4 * (k & 7), 4, PUT)','two lists share one note'),
('g_noteplace','cmd((u32 *)tmpq + (k & 3), S_pool + NOTE + 4 * k','cmd((u32 *)tmpq + (k & 3), S_pool + 0xc00 + NOTE + 4 * k','note at another place (36fc00 = order)'),
('g_sum','q = spu_add(q, spu_rlqwbyte(q, 4)); o = spu_extract(q, 0); if (o <= 64) b += o;','o = spu_extract(q, 0); if (o <= 64) b += o;','sum of the notes wrong'),
('g_nosum','if (o <= 64) b += o;','','own pieces of the picture before not given back'),
('g_top','if (d->vb + ((p->hi + 4) << sh) > TOP) goto wide;','','no look at the end of the memory (corners)'),
('g_top2',' || spu_extract(a, 3) > TOP - IO - 2 * n) return z;',') return z;','no look at the end of the memory (indices)'),
('g_over','if (w > e) S_dead = S_chk = 1;','','a cut command is not noticed'),
('g_call','u32 f = S_full; S_full = 1; walk(','u32 f = S_full; walk(','a draw in a called block is collected'),
('g_dead','if (S_dead || a > TOP - IBS) { S_dead = 1; return; }','if (a > TOP - IBS) { S_dead = 1; return; }','a call behind a cut command is still read'),
('g_far','if (S_dead || a > TOP - IBS) { S_dead = 1; return; }','if (S_dead) return;','a call to an address that is not there is read'),
('g_deep','if (sp < 0x3b900) S_on = 0;','(void)sp;','no look at the stack of the job'),
('g_zero',' if (w > e) w = e; continue; }',' continue; }','zero words behind the end of a piece count as a cut command'),
]
N=[]
for n,a,b,t in M:
    if a==b: continue
    if s.count(a)!=1: print('??',n,s.count(a)); continue
    open('@BO3@/build/wf2/attack_models_b/filt/mut2/%s.c'%n,'w',encoding='utf8',newline='\n').write(s.replace(a,b)); N.append(n)
open('@BO3@/build/wf2/attack_models_b/filt/mut2/list.txt','w',newline='\n').write('\n'.join(N)+'\n'); print(len(N),*N)
