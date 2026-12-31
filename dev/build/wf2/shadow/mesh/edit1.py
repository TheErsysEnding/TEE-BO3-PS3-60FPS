s=open('base_cut.c',encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
rep(''' * This is the version of the checker (attack_shadow), changes against the author's version of 00:03: see the words "checked:" */''',''' * This is the version of the checker (attack_shadow), changes against the author's version of 00:03: see the words "checked:"
 * SECOND STAGE ("mesh:"): in the two sun maps a thing with the plain program of nine instructions gets more than a short list: its corners are stored as finished world coordinates, calculated exactly like the chip does it. From then
 * on it needs no commands of its own: its triangles go into one common draw with a program of four instructions. The common draw is called at the place of the first such thing (so all other registers are the ones of the game),
 * its commands are written when the map is finished */''')
# units of 48 bytes: 4 finished corners of 12 bytes
rep('#define RA ((START - OFF_LIST) / 16)      /* room for lists in units of 16 bytes: first pool */','#define UNIT 48                           /* mesh: units of the ring: 4 corners of 12 bytes */\n#define RA ((START - OFF_LIST) / UNIT)    /* room for lists in units: first pool */')
rep('#define RB ((START - 0x80) / 16)          /* second pool */','#define RB ((START - 0x80) / UNIT)        /* second pool */')
rep('#define SAFE 24576                        /* 384 KB in front','#define SAFE 4096                         /* mesh: 192 KB (checked: 384 KB) in front')
rep('#define KEEP 0xffff\n','#define KEEP 0xffff\n#define WORLD 0x8000                      /* mesh: this entry is an index list with finished world corners behind it */\n#if START > 0xc0000\n#error corner numbers have 16 bit: 65536 x 12 bytes = one pool\n#endif\n#define TMAX 128                          /* mesh: larger things keep a list of their own: they need the most memory and win the least */\n#define UNITS(n) (((n) + UNIT - 1) / UNIT)\n')
rep('return i < RA ? poolA + OFF_LIST + 16 * i : poolB + 0x80 + 16 * (i - RA); }','return i < RA ? poolA + OFF_LIST + UNIT * i : poolB + 0x80 + UNIT * (i - RA); }')
rep('bt = bt0 = sel ? 1024 : 2048; bu = bu0 = sel ? 256 : 512;','bt = bt0 = sel ? 1024 : 2048; bu = bu0 = sel ? 256 : 512;')
rep('if (!(bigp = alloc((6 * tri + 15) >> 4, 0, 0))) return full = 1;','if (!(bigp = alloc(UNITS(6 * tri), 0, 0))) return full = 1;')
rep('r = (6 * (t - nfl * FULL) + 15) >> 4;','r = UNITS(6 * (t - nfl * FULL));')
rep('if (r) ch(LS_OUT, off + nfl * 6 * FULL, 16 * r, PUT);','if (r) ch(LS_OUT, off + nfl * 6 * FULL, UNIT * r, PUT);')
# state of the common draw
rep('static u32 vpid[4], vpgood[4], vpn;','static u32 vpid[4], vpgood[4], vpn;\nstatic u32 sub, noway, spos, low; static vu cw_, fw_, st0, st1;            /* mesh: place of the common draw (0: none open), not possible in this job, corner address of the thing where the draw is called, lower pool; cw_: words of the first pool (from the front, word 0 stays free), of the second one (from the end) in LS_W, short lists used, indices saved; fw_: index numbers of the two pools; state of the chip where the draw is called */\n#define na ((u32 *)&cw_)[0]\n#define nb ((u32 *)&cw_)[1]\n#define nhit ((u32 *)&cw_)[2]\n#define nsave ((u32 *)&cw_)[3]')
# exact program: a sum over its words
rep('''        if (k != n) ok = 0; }
    vpid''','''        if (k != n) ok = 0;
        if (ok && n == 9) { for (i = 7, w = 0, a = 0; i < 50; i++) { w = (w << 5 | w >> 27) ^ buf[i]; a = (a << 7 | a >> 25) + w; } if (w == 0x29d28c37 && a == 0xb81285c6) ok = 2; } }      /* mesh: exactly these nine instructions in this order (a sum over the piece of commands) */
    vpid''')
rep('#define FULL 1360                         /* triangles in LS_OUT (8160 bytes) */','#define FULL 1024                         /* triangles in LS_OUT (6144 bytes) */')
open('cut.c','w',encoding='utf8',newline='\n').write(s)
