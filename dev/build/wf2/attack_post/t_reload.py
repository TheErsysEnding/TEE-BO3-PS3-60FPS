"""only the programs in the chip's memory are the game's again, the heads in main memory are still ours (loaded again without the heads)"""
import sys, struct; D0 = '@BO3@/build/wf2/attack_post/'; sys.path[:0] = [D0]
import t_fix as F
ok = []; P = F.P
def say(x, g): ok.append(bool(g)); print(('ok    ' if g else 'WRONG ') + x)
t = F.T(); m = t.m; [t.stub(n) for n in P]; S = 0x195b7f0 + 7300; o1, o2 = struct.unpack('>2H', m.read(F.SYM['fix_tab'] + 192 + 56, 4)); num = lambda o: struct.unpack('>4f', b''.join(struct.pack('>I', F.chk.SW(x)) for x in struct.unpack('>4I', t.place('fx')[o:o + 16])))
for n in P: m.write(P[n][0], F.OLD[n])
[t.stub(n) for n in P]; say('same picture size: the game\'s programs run with our heads (enough registers: %s), nothing written into them' % {n: t.head(n)[2] for n in P}, all(t.place(n) == F.OLD[n] and t.head(n)[2] >= P[n][2] >> 8 & 255 for n in P))
m.w32(S, 1280); m.w32(S + 4, 600); t.stub('fx'); say('other picture size: no numbers written into the game\'s program', t.place('fx') == F.OLD['fx']); t.stub('fx'); say('next draw: exchanged again, numbers of the new size %.0f x %.0f' % (.33 / num(o1)[0], .33 / num(o1)[1]), t.what('fx') == 'ours' and abs(.33 / num(o1)[0] - 1280) < .1 and abs(.33 / num(o1)[1] - 600) < .1)
for n in P: m.write(P[n][0], F.OLD[n])
m.write(F.W, bytes(128)); [t.stub(n) for n in P]; say('work memory cleared as well: exchanged', all(t.what(n) == 'ours' and t.head(n)[14] == 0x7e for n in P))
for n in P: m.write(P[n][0], F.OLD[n])
m.write(F.W, bytes(128)); m.w32(F.W, 1); [t.stub(n) for n in P]; say('... with switch 1: the game\'s programs and heads', all(t.place(n) == F.OLD[n] and t.head(n)[:4] == struct.pack('>I', P[n][2]) and t.head(n)[14:] == b'\0\0' for n in P)); m.w32(F.W, 0); [t.stub(n) for n in P]; say('... switch 0: ours', all(t.what(n) == 'ours' for n in P))
for n in P: b = bytearray(F.OLD[n]); b[40] ^= 4; m.write(P[n][0], bytes(b)); m.write(F.W, bytes(128)); t.stub(n); t.stub(n); ok.append(t.place(n) == bytes(b))
say('a program that is neither the game\'s nor ours under our head: left alone', all(ok[-4:])); m.close(); print('ALL RIGHT' if all(ok) else 'SOMETHING IS WRONG')
