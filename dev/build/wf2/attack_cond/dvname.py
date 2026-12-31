"""dvname.py: guesses the names behind the three name hashes (screen for two players)"""
import itertools
def h(s):
    x = 0x4B9ACE2F
    for c in s.lower().encode(): x = ((c ^ x) * 0x1000193) & 0xffffffff
    return x * 0x1000193 & 0xffffffff
def h2(s):
    x = 0x4B9ACE2F
    for c in s.lower().encode(): x = ((c ^ x) * 0x1000193) & 0xffffffff
    return x
W = {0x063d257b, 0xbb01d0f4, 0xdd3c2933, 0xbde200e6, 0xebc64411, 0x61a25620, 0x13a69124, 0xd076c835}
print('%x %x' % (h('r_lodBiasRigid'), h2('r_lodBiasRigid')))
P = ['r_', 'cg_', 'ui_', '', 'r_split', 'com_', 'splitscreen_']
A = 'dualPlay dualView simulView dualplay splitscreen splitScreen stereo stereo3D 3D extracam anaglyph sbs sideBySide dual hdmi3D dualViewport fullscreen fullScreen letterbox pillarbox border borders black blackBars wide widescreen expand expanded horizontal vertical hsplit vsplit half halfWidth squeeze squash aspect bars clear clearBorders sides one oneBorder single playbar expandFull'.split()
B = ['', 'Enable', 'Enabled', 'Active', 'Mode', 'Expand', 'Expanded', 'Full', 'FullScreen', 'Fullscreen', 'Border', 'Borders', 'Clear', 'ClearOnce', 'Once', 'Horizontal', 'Vertical', 'Wide', 'Glasses', 'Split', '_enable', '_enabled', '_active', 'DrawOnce', 'Optimize', 'Debug', 'Test', 'Lite', 'Stretch', 'Eye', 'Swap', 'Only', 'OnlyOnce', 'Blackbars', 'BlackBars', 'Letterbox', 'Pillarbox', 'SideBySide', 'TopBottom', 'Interlaced', 'HalfRes', 'Aspect', 'PartialBorders', 'Bars', '3D', 'Stereo']
for p in P:
    for a in A:
        for b in B:
            for c in (B if len(p) else ['']):
                s = p + a + b + c
                for f, n in ((h, 'h'), (h2, 'h2')):
                    if f(s) in W: print('%x' % f(s), s, n)
