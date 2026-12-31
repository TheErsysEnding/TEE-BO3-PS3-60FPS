"""Pictures of menus and actions in the running match (needs the measuring EBOOT with plugin): uitest.py name   -> logs/shots/name_*.png, overview name_alle.png"""
import sys, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from still import *; from phases import HOME
B = {0: (0x23b0000, 5120, 1280, 1080), 1: (0x2900000, 5120, 1280, 1080)}
T = [('spiel', HOME + '; wait 900; '), ('tafel', 'pad 1500 0001; '), ('zielen', 'pad 900 0400; '), ('nachladen', 'pad 120 8000; wait 500; '), ('waffe', 'pad 120 1000; wait 450; '), ('granate', 'pad 300 0200; wait 700; '), ('springen', 'pad 120 4000; wait 250; '),
     ('pause', 'pad 150 0008; wait 1800; '), ('pause2', 'wait 1500; '), ('weiter', 'pad 150 0008; wait 1200; '), ('messer', 'pad 100 0004; wait 200; ')]
if __name__ == '__main__':
    f = ftp(); send(f, 'gpu 1; take 1; wait 200', 20, 1); O = []
    for n, c in T: p = still(f, sys.argv[1] + '_' + n, B, c); O.append((n, p)); print(n, p[0].split('/')[-1])
    print(send(f, 'gpu 0; where; r32 2c90e40 4', 20, 1).strip()[-260:]); f.quit()
    im = Image.new('RGB', (4 * 480, 6 * 270))
    for k, (n, p) in enumerate(O):
        for j, q in enumerate(p[:2]): im.paste(Image.open(q).resize((480, 270)), (((2 * k + j) % 4) * 480, ((2 * k + j) // 4) * 270))
    im.save(S + sys.argv[1] + '_alle.png')
