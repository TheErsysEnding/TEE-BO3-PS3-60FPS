"""mkpoke.py : makes pokesim.c out of the chip simulator (build/wf2/sim/rsxsim.c) with one more option:
   -poke address=file ...   other words in the recorded memory (3....... main memory, also commands of the main stream; c....... the chip's memory, for example pixel programs)"""
import re
S=open('@BO3@/build/wf2/sim/rsxsim.c',encoding='utf8').read()
def rep(a,b,n=1):
    global S
    assert S.count(a)==n,(a,S.count(a)); S=S.replace(a,b)
rep('static void load(const char *fn, Ctx *c, int two) {','static struct { u32 a, n; u8 *p; } poke_[16]; static int npoke_;\nstatic void load(const char *fn, Ctx *c, int two) {')
rep('static int cmdword(u32 a, u32 *w) { int k;','static int cmdword(u32 a, u32 *w) { int k; for (k = 0; k < npoke_; k++) if (a >= poke_[k].a && a - poke_[k].a + 4 <= poke_[k].n) { *w = be32(poke_[k].p + (a - poke_[k].a)); return 1; }')
rep('q->rep = calloc(1 << 20, 4); q->cond = 1; }','for (j = 0; j < npoke_; j++) { int l_ = poke_[j].a >= 0xc0000000u ? 0 : 1; u32 of_ = poke_[j].a - (l_ ? 0x30000000u : 0xc0000000u); if (of_ + poke_[j].n <= q->msize[l_]) memcpy(q->mem[l_] + of_, poke_[j].p, poke_[j].n); }\n        q->rep = calloc(1 << 20, 4); q->cond = 1; }')
rep('else if (!strcmp(a, "-statb")) statb = v[++i];','''else if (!strcmp(a, "-statb")) statb = v[++i];
        else if (!strcmp(a, "-poke")) { while (i + 1 < n && strchr(v[i + 1], '=') && v[i + 1][0] != '-' && npoke_ < 16) { q = v[++i]; char *e = strchr(q, '='); *e++ = 0; poke_[npoke_].a = strtoul(q, 0, 16); poke_[npoke_].p = slurp(e, &len); poke_[npoke_].n = len; npoke_++; } }''')
rep('else if (!strcmp(a, "-poke")) {','else if (!strcmp(a, "-shift")) o_shift = atof(v[++i]);\n        else if (!strcmp(a, "-chip8")) o_chip8 = atoi(v[++i]);\n        else if (!strcmp(a, "-poke")) {')
S=S.replace('#include "texture.h"','#include "texture_chip.h"'); S=re.sub(r'#include "((?!texture_chip)\w+\.h)"',r'#include "../../sim/\1"',S)
open('@BO3@/build/wf2/attack_rep/sim/pokesim.c','w',encoding='utf8',newline='\n').write(S)
