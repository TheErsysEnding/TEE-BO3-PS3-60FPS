"""touch.py: patches my copy of the simulator: maps of the 16 byte words that instructions and transfers read / write (TOUCH=file), transfers to the local store that arrive late (LATE=1: at the wait for their tag)"""
p='lit/spu/spusim.h'; t=open(p,encoding='utf8').read()
if 'tmap' not in t:
    t=t.replace('static inline Q ld(u32 a) { Q q; int i; a &= 0x3fff0;','extern u8 tmap[0x4000];\nstatic inline Q ld(u32 a) { Q q; int i; a &= 0x3fff0; tmap[a >> 4] |= 1;').replace('static inline void st(u32 a, Q q) { int i; a &= 0x3fff0;','static inline void st(u32 a, Q q) { int i; a &= 0x3fff0; tmap[a >> 4] |= 2;'); assert t.count('tmap')==3; open(p,'w',encoding='utf8',newline='\n').write(t)
p='lit/spu/jobsim.c'; t=open(p,encoding='utf8').read()
if 'tmap' not in t:
    t=t.replace('int run(u32 pc);','u8 tmap[0x4000]; static int late; static struct { u32 l, n, tag; u8 d[0x4000]; } LT[64]; static int nlt;\nint run(u32 pc);',1)
    t=t.replace('if (n) { if (c & 0x40) memcpy(LS + l, mem(ea, n), n); else memcpy(mem(ea, n), LS + l, n); } }','''if (n) { u32 q; for (q = l >> 4; q <= (l + n - 1) >> 4; q++) tmap[q] |= c & 0x40 ? 8 : 4;
        if (c & 0x40) { u8 *s = mem(ea, n); if (late && nlt < 64) { LT[nlt].l = l; LT[nlt].n = n; LT[nlt].tag = mfc[4]; memcpy(LT[nlt++].d, s, n); for (q = 0; q < n; q++) LS[l + q] = rand(); } else memcpy(LS + l, s, n); } else memcpy(mem(ea, n), LS + l, n); } }
static void arrive(u32 mask) { int i, j = 0; for (i = 0; i < nlt; i++) if (mask >> (LT[i].tag & 31) & 1) memcpy(LS + LT[i].l, LT[i].d, LT[i].n); else { if (i != j) LT[j] = LT[i]; j++; } nlt = j; }''')
    t=t.replace('Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) q.w[0] = mfc[6];','Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) { q.w[0] = mfc[6]; arrive(mfc[6]); }')
    t=t.replace("plog = getenv(\"LOG\") ? 1 : 0;","plog = getenv(\"LOG\") ? 1 : 0; late = getenv(\"LATE\") ? 1 : 0;")
    t=t.replace("fclose(g); if (getenv(\"PROF\"))","fclose(g); if (nlt) printf(\"%d transfers never waited for\\n\", nlt); if (getenv(\"TOUCH\")) { FILE *q = fopen(getenv(\"TOUCH\"), \"wb\"); fwrite(tmap, 1, sizeof tmap, q); fclose(q); } if (getenv(\"PROF\"))")
    assert t.count('tmap')>=4 and 'arrive(mfc[6])' in t; open(p,'w',encoding='utf8',newline='\n').write(t)
print(open('lit/spu/jobsim.c').read().count('late'))
