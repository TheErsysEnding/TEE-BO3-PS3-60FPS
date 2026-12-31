"""uiseq.py name "commands" "commands" ...: runs each command list in the match and puts one picture per step into logs/shots/name_seq.png"""
import sys; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from still import *
B = {0: (0x23b0000, 5120, 1280, 1080)}
f = ftp(); send(f, 'gpu 1; take 1; wait 100', 20, 1); O = [still(f, '%s_%d' % (sys.argv[1], k), B, c + '; ' if c else '')[0] for k, c in enumerate(sys.argv[2:])]; f.quit()
n = len(O); im = Image.new('RGB', (3 * 480, (n + 2) // 3 * 270)); [im.paste(Image.open(q).resize((480, 270)), (k % 3 * 480, k // 3 * 270)) for k, q in enumerate(O)]; im.save(S + sys.argv[1] + '_seq.png')
