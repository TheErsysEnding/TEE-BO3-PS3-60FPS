import sys; src = open('glow8.py', encoding='utf8').read().split("def rep(n, new)")[0]; exec(src)
d = np.abs(old - real); print('mean difference per channel', d.mean((0, 1)), 'pixels with > 8:', (d.max(-1) > 8).sum()); ys, xs = np.where(d.max(-1) > 8); print('box of the big ones', xs.min(), xs.max(), ys.min(), ys.max())
for y, x in ((100, 100), (100, 800), (300, 480), (600, 200), (700, 900)): print(y, x, 'mine', old[y, x], 'recorded', real[y, x], 'scene %08x' % S[y, x], 'glow', G[y, x])
c = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1], [.5, .5, .5]], np.float32); print('cube at corners', (tri(c) * 255).round(1).tolist())
