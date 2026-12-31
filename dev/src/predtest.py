"""Checks the kept prediction against the whole calculation in different situations: predtest.py [names]"""
import sys, struct; sys.path.insert(0, '@BO3@/src'); from ab2 import *; import pred, phases, ldfile
T = {'stehen': 'wait 7000', 'laufen': 'pad 1800 0 128 0; pad 1800 0 128 255; pad 1800 0 0 128; pad 1800 0 255 128', 'drehen': 'pad 7000 0 128 128 190 128', 'schiessen': 'pad 100 0800; wait 700; ' * 8, 'zielen+laufen': 'pad 1800 0400 128 60; pad 1800 0400 128 196; pad 1800 0400 60 128; pad 1800 0400 196 128',
     'sprinten': 'pad 1500 0004 128 0; pad 1500 0004 128 255; pad 1500 0004 128 0; pad 1500 0004 128 255', 'springen': 'pad 100 4000; wait 900; ' * 6, 'nachladen': 'pad 100 0800; wait 300; pad 100 8000; wait 3000; ' * 2, 'ducken': 'pad 100 2000; wait 1200; pad 1500 0 128 0; pad 100 2000; wait 1000; pad 1500 0 128 255; pad 100 4000; wait 500',
     'laufen+drehen': 'pad 3500 0 128 0 170 128; pad 3500 0 128 0 80 128', 'springen im Lauf': 'pad 400 0 128 0; pad 100 4000 128 0; pad 900 0 128 0; pad 400 0 128 255; pad 100 4000 128 255; pad 900 0 128 255; ' * 2, 'Messer': 'pad 100 0004; wait 1200; ' * 5, 'Waffe wechseln': 'pad 100 1000; wait 1800; ' * 3, 'Granate': 'pad 400 0200; wait 2500; ' * 2}
def run(f, names, home=True, log=True):
    for n in names:
        if home: send(f, phases.HOME + '; wait 1000', 20, 2)
        pred.clear(f); a = send(f, 'where; ' + T[n].rstrip('; ') + '; where', 30, 5); P = re.findall(r'pos (\S+ \S+ \S+)', a); print('==', n, ' -> '.join(P)); pred.stat(f)
        if log: pred.log(f)
if __name__ == '__main__': f = ftp(); run(f, sys.argv[1:] or T); f.quit()
