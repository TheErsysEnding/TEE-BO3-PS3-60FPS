"""mutate.py: deliberate mistakes in the author's filter; each one is built as mut/<name>.c and must be found by my simulator (sim/mut.sh)"""
import sys
s=open('@BO3@/build/wf2/attack_models_b/filt/orig.c',encoding='utf8').read()
M=[('cmdput','T_OUT + (S_half ^ 1), PUTF); B[2] += n; }','T_OUT + (S_half ^ 1), PUT); B[2] += n; }','commands without fence'),
('noswapwait','S_half ^= 1; S_swp++; done(1 << (T_OUT + S_half));','S_half ^= 1; S_swp++;','output half used again without waiting'),
('noendwait','    done(3 << T_OUT);\n','','no waiting at the end'),
('nolastswap','run(); if (S_oe) swap(1); }','run(); }','last lists are not sent'),
('nocornerwait','if (p->n0) { done(1 << (T_POS + (pw & 7)));','if (p->n0) {','corners used before they are there'),
('noindexwait','done(1 << p->tag); p->seen = 1;','p->seen = 1;','indices used before they are there'),
('nosync','   sync\\n"\n    "1: br     go','   nop\\n"\n    "1: br     go','no sync behind the second load'),
('ringover','if ((int)(nh - spu_extract(v, 0)) > RING) return 0;','if ((int)(nh - spu_extract(v, 0)) > RING + 64) return 0;','window of the corners runs over places in use'),
('ibover','if (pos + len - it > IBS) return 0;','if (pos + len - it > IBS + 512) return 0;','index buffer runs over places in use'),
('nolimit','if (o + n > head[3]) return ~0u;','','limit of the command memory not looked at'),
('noretry','} while (spu_readch(MFC_RdAtomicStat) & 1);\n    return S_pool + o;','} while (spu_readch(MFC_RdAtomicStat) & 0);\n    return S_pool + o;','failed atomic write not repeated'),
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
('atomwait','(void)spu_readch(MFC_RdAtomicStat); o = *p;','o = *p; (void)spu_readch(MFC_RdAtomicStat);','counter read before the answer'),
]
N=[]
for n,a,b,t in M:
    if a==b: continue
    if s.count(a)!=1: print('??',n,s.count(a)); continue
    open('@BO3@/build/wf2/attack_models_b/filt/mut/%s.c'%n,'w',encoding='utf8',newline='\n').write(s.replace(a,b)); N.append(n)
open('@BO3@/build/wf2/attack_models_b/filt/mut/list.txt','w',newline='\n').write('\n'.join(N)+'\n'); print(len(N),*N)
