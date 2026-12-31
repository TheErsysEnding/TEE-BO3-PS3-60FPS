/* cut.h: places and sizes of the part "cut" (shortened index lists for things that stand still, shadow maps) */
#ifndef START
#define START     0xc0000                 /* so much of each of the two command pools is taken out of the game's use (from the beginning), multiple of 0x10000 */
#endif
#ifndef HEAD_EA
#define HEAD_EA   0x2c9e900               /* 128 bytes of work memory */
#endif
#define LS_CODE   0x27000
#define FIRST     0x4000                  /* so much of the program is loaded by the stub, the rest by its own first instructions */
#define LS_HEAD   0x27010                 /* word: address of the header (HEAD_EA is only the value for the tests on the PC) */
#define LS_TAB    0x2bd00                 /* 32 KB: the table of this map */
#define LS_SEEN   0x33d00                 /* 4 KB: keys met once */
#define LS_IDX    0x34d00                 /* one piece of an index list, 512 triangles */
#define LS_OUT    0x35980                 /* the shortened list, 1024 triangles at a time; at the end of the map the commands of the common draw */
#define LS_POS    0x371e0                 /* corners of one piece: at most NPOS */
#define NPOS      1200                    /* multiple of 32 */
#define LS_W      0x39760                 /* the common draw of the finished things: words (number of indices - 1) << 24 | first index; first pool from the front, second one from the end */
#ifndef CAPW
#define CAPW 1408
#endif
#define LS_END    0x3ad60                 /* the stack of the job stays above 3b750 */
#define FLAG_LS   0x268c0                 /* a cell of the job's cleared data that nobody uses: ffffffc0 = our code is there (and only 64 and more indices count) */
/* inside the first pool, behind a line with the mark: tables (far sun map 32 KB, near sun map 16 KB, lamps 16 KB), keys met once (3 x 4 KB), then lists */
#define OFF_TAB   0x80
#define OFF_SEEN  0x10080
#define OFF_LIST  0x13080
#define MARK0     0x53434c31
#define MARK1     0x5a7e11b0
/* header, words: 0 switch (1 on), 1 START (written by the PPE in every picture), 2 state (0, 1 waiting, 2 clearing, 3 ready, 9 given up), 3 number of the picture in which the waiting began, 4 position in the ring, 5 6 pools, 7 time of this picture (PPE, 0.82 ms),
 * 8 lists made, 9 triangles before, 10 after, 11 time of the last picture with a sun map, 12 13 14 far sun map: jobs, short lists used in the last job, indices saved in the last job, 16.. near sun map, 20.. lamps,
 * 24 not 0: the game gets its memory back or has it (cut.S), 25 number of this picture (PPE), 26 27 number of the last picture that took room in the ring, how much (16 byte units), 28 largest use of a command pool so far (PPE) */
