/* cut.h: places and sizes of the part "cut" (shortened index lists for things that stand still, shadow maps) */
#define START     0x70000                 /* so much of each of the two command pools is taken out of the game's use (from the beginning), multiple of 0x10000 */
#ifndef HEAD_EA
#define HEAD_EA   0x2c99000               /* 128 bytes of work memory */
#endif
#define LS_CODE   0x27000
#define LS_TAB    0x2a000                 /* 32 KB: the table of this map */
#define LS_SEEN   0x32000                 /* 4 KB: keys met before (rigid models) */
#define LS_IDX    0x33000                 /* one piece of an index list, 512 triangles */
#define LS_OUT    0x33d00                 /* the shortened list, at most 8 KB */
#define LS_POS    0x35e00                 /* corners of one piece: at most NPOS */
#define NPOS      2560
#define LS_END    0x3ae00                 /* the stack of the job stays above 3b750 */
#define FLAG_LS   0x268c0                 /* a cell of the job's cleared data that nobody uses: not 0 = our code is there */
/* inside the first pool, behind a line with the mark: table far map, table other maps, seen far, seen others, then lists */
#define OFF_TAB   0x80
#define OFF_SEEN  0xc080
#define OFF_LIST  0xe080
#define MARK0     0x53434c31
#define MARK1     0x5a7e11b0
