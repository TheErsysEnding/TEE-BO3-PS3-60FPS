"""mk.py : makes repsim.c out of the chip simulator (build/wf2/sim/rsxsim.c): the reports of the pixel counters lie in real memory, as method 1a8 says (main memory or the chip's),
and run B gets the commands of part rep: object feed0000 in front of every list, bad68000 behind it, the clear of rep_fill (words out of the built binary) at its place.
New options:  -rep table.bin,address,place   run B with rep: words of the table, where they stand in the stream, place of the ones in the chip's memory
              -lamps a,b,c,d                 these jump words of the main stream are left out in BOTH runs (a picture without lamp maps)
              -bad n                         deliberate mistakes: 1 no object change in front of the first list with counters, 2 object is not set back, 3 object set back too early (in front of the jump),
                                             4 no object in front of the lists of step 16 and later, 5 counters of run B written to the chip one number too far"""
import re
S=open('@BO3@/build/wf2/sim/rsxsim.c',encoding='utf8').read()
def rep(a,b,n=1):
    global S
    assert S.count(a)==n,(a,S.count(a)); S=S.replace(a,b)
rep('static void method(Ctx *c, u32 a, u32 m, u32 v) {','''static void method(Ctx *c, u32 a, u32 m, u32 v);
static u32 rmain[2][1 << 20], repobj[2] = { 0xbad68000, 0xbad68000 }, repstat[2][4], o_repat, o_replace, reptab[64], nreptab, o_bad, lamps[16], nlamps, quiet; static int o_rep;
static void report(Ctx *c, u32 v) { u32 q = v & 0xffffff, ob = repobj[c->id]; if (o_bad == 5 && c->id && ob == 0xfeed0000 && q >= 0x20000) q += 16; if (q >= 0x20000) repstat[c->id][ob == 0xfeed0000]++; if (ob == 0xfeed0000) { u8 *p = c->mem[0] + q; wbe32(p, 0x11111111); wbe32(p + 4, 0x22222222); wbe32(p + 8, c->zcount); wbe32(p + 12, 0); } else rmain[c->id][q >> 4] = c->zcount; }
static int condval(Ctx *c, u32 v) { u32 q = v & 0xffffff, ob = repobj[c->id]; repstat[c->id][2 + (ob == 0xfeed0000)]++; return (ob == 0xfeed0000 ? be32(c->mem[0] + q + 8) : rmain[c->id][q >> 4]) != 0; }
static void method(Ctx *c, u32 a, u32 m, u32 v) {''')
rep('case 0x1800: if (c->id && mvskip && c->step == mvst && mvphase) return; if (v >> 24 == 1 && (v >> 4 & 0xfffff) < (1 << 20)) c->rep[v >> 4 & 0xfffff] = c->zcount; return;','case 0x1a8: repobj[c->id] = v; return; case 0x1800: if (v >> 24 == 1) report(c, v); return;')
rep('c->cond = v >> 24 == 2 && !o_nocond ? c->rep[v >> 4 & 0xfffff] != 0 : 1; return;','c->cond = v >> 24 == 2 && !o_nocond ? condval(c, v) : 1; return;')
rep('u32 t = hdr[4] + (w & 0x1ffffffc); if (t == a) { if (!dry) printf("walk: chip waits at %08x\\n", a); break; } a = t; continue; }','''u32 t = hdr[4] + (w & 0x1ffffffc); if (t == a) { if (!dry) printf("walk: chip waits at %08x\\n", a); break; }
            { int q, lamp = 0; for (q = 0; q < (int)nlamps; q++) lamp |= lamps[q] == a; if (lamp) { a += 4; continue; } }
            if (!dry && two && o_rep) { int mm = a >> 20 == start >> 20, tm = t >> 20 == start >> 20; static int nl; if (mm && !tm) { nl++; if (!(o_bad == 1 && nl == 8) && !(o_bad == 4 && c[1].step >= 16)) method(&c[1], a, 0x1a8, 0xfeed0000); if (o_bad == 3) method(&c[1], a, 0x1a8, 0xbad68000); } if (!mm && tm && o_bad != 2) method(&c[1], a, 0x1a8, 0xbad68000); }
            a = t; continue; }''')
rep('if (nnol && !dry && is_nolist(a))','''if (!dry && o_rep && a == o_repat) { u32 k = 0, i_, one = 0; printf("table of rep_fill at %08x, window offset now %08x\\n", a, R(&c[1], 0x2b8)); quiet = 1; while (k < nreptab) { u32 h = reptab[k++], nn = h >> 18 & 0x7ff, mm = h & 0xfffc, j; for (j = 0; j < nn; j++) method(&c[1], a, mm + 4 * j, reptab[k++]); } quiet = 0;
            for (i_ = 0; i_ < 16384; i_++) one += be32(c[1].mem[0] + o_replace + 4 * i_) == 1; printf("words of the 16384 at c%07x that are 1 now: %u\\n", o_replace, one); }
        if (nnol && !dry && is_nolist(a))''')
# surfaces drawn by the table are not compared
k=S.index('static void touch('); j=S.index('{',k); S=S[:j+1]+' extern int quiet_(void); if (quiet_()) return; '+S[j+1:]
rep('static void report(Ctx *c, u32 v)','int quiet_(void) { return quiet; }\nstatic void report(Ctx *c, u32 v)')
rep('else if (!strcmp(a, "-statb")) statb = v[++i];','''else if (!strcmp(a, "-statb")) statb = v[++i];
        else if (!strcmp(a, "-rep")) { two = 1; o_rep = 1; char fn_[300]; sscanf(v[++i], "%299[^,],%x,%x", fn_, &o_repat, &o_replace); u8 *b_ = slurp(fn_, &len); nreptab = len / 4; for (int k_ = 0; k_ < (int)nreptab; k_++) reptab[k_] = be32(b_ + 4 * k_); }
        else if (!strcmp(a, "-lamps")) { for (q = strtok(v[++i], ","); q && nlamps < 16; q = strtok(0, ",")) lamps[nlamps++] = strtoul(q, 0, 16); }
        else if (!strcmp(a, "-bad")) o_bad = atoi(v[++i]);''')
rep('if (two) printf(total_diff ?','if (o_rep) printf("numbers from 8192 on: run A %u reports to main memory, %u to the chip, %u conditions from main memory, %u from the chip; run B %u, %u, %u, %u\\n", repstat[0][0], repstat[0][1], repstat[0][2], repstat[0][3], repstat[1][0], repstat[1][1], repstat[1][2], repstat[1][3]); if (two) printf(total_diff ?')
S=re.sub(r'#include "(\w+\.h)"',r'#include "../../sim/\1"',S)
open('@BO3@/build/wf2/attack_rep/sim/repsim.c','w',encoding='utf8',newline='\n').write(S)
