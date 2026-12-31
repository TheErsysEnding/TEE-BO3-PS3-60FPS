"""build.py: pose2.c + pose2.S -> parts/pose2.S -> final/pose2.S"""
import mk, shutil, re
b, y = mk.build('pose2', 0xd3ee00, ['-DSETS=16u'], WORK=0x2c9b900); s = open(mk.D + 'parts/pose2.S', encoding='utf8').read(); shutil.copyfile(mk.D + 'parts/pose2.S', mk.D + 'final/pose2.S')
f = None; bad = {}
for l in s.split('\n'):
    q = re.match(r'^(\.?[a-z]\w*):', l); f = q.group(1) if q else f
    if re.match(r'\s+(mfcr|slw|srw|sraw|rlwnm|rotlw|mulli?\w*|lha|lwa|stmw|lmw|divw|mtcr\w*|\w+\.)\s', l): bad.setdefault(f, []).append(l.split()[0])
print(len(b), 'bytes', {k: '%x' % v for k, v in y.items() if not k.startswith(('.L', 'L'))}); print('slow instructions per function:', {k: ' '.join(v) for k, v in bad.items()})
