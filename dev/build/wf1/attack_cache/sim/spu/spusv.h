/* the whole state of one SPE */
typedef struct { Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, missed, rdy[129], lastcyc, hintt; u32 hintat, hintto; int lastpipe; u64 pcyc; u32 lastpc; u64 dman, dmab; int natom; u32 mfc[8], mask11, rsv_ea; u8 rsv_cp[128]; int rsv_ok, atst; } SV;
void spu_save(SV *s), spu_load(const SV *s); extern void (*spu_yield)(int); extern int rsv_on; extern u64 nlost;
