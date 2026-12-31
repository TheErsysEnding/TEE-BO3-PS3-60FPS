"""spuklive.py [load | check]: the faster shortener for pixel programs (spe/fpo_spuk.c keeps the last nine finished programs in the local store) live over version 19 / 20: loads it to db0000 and prints the words for "alt" (fpo_spu.c, dc8400) and "neu".
Only the three words of the piece that fetches it are different, so it can be switched while the game runs (a job that already runs keeps what it has).  Counters: switch word 2 (address + 4) counts, see fpo_spuk.c."""
import sys, struct; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
AT = 0xdb0000; IMG = 0xbe8680 + 0x5900; B = '@BO3@/build/spe20/'; b = open(B + 'fpo_live.bin', 'rb').read(); s = open(B + 'stub.bin', 'rb').read(); o = open('@BO3@/build/spe/out/stub.bin', 'rb').read()
D = [(IMG + i, o[i:i + 4].hex(), s[i:i + 4].hex()) for i in range(0, len(s), 4) if s[i:i + 4] != o[i:i + 4]]; ALT = ['code %x %s' % (a, x) for a, x, y in D]; NEU = ['code %x %s' % (a, y) for a, x, y in D]
if __name__ == '__main__':
    print('alt=' + ','.join(ALT)); print('neu=' + ','.join(NEU))
    if A and A[0] == 'load':
        from remote import send; from ps3 import ftp; import ldfile
        f = ftp(); print(ldfile.load(f, [(AT, b)]).strip()[-80:]); print(send(f, 'r32 %x 8; r32 %x 5; where' % (AT, IMG + 0x38), 12, 1).strip()[-400:]); f.quit()
