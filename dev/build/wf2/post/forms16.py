"""forms16.py: FZ5: depth copy (step 23) like FZ4 of forms13.py, but all three bytes rounded as in the game: the chip hands out k / 255 as a half float (measured 01:14, texprec), without the rounding the high byte of the fraction is up to 1/4096 wrong.  Same number of instructions and passes"""
FZ5 = '''TEX R0.xyw, f[TEX0] tex0
MAD R0.xyw, R0, {255, 0.5, -126.5}.x, {255, 0.5, -126.5}.yyyz
FLR R0.xyw, R0
DP2A R0.x, R0, {%r, %r, 1}, {%r, %r, 1}.z
EX2 R0.w, R0.w
MUL_sat R0.y, R0.x, R0.w
MUL R0.w, R0.x, R0.w
MAD R0, R0.w, {1e-19}.x, R0.y''' % ((256 / 65535, 1 / 65535) * 2)
if __name__ == '__main__':
    import sys, subprocess; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
    import forms13, cyc; from fx import asm
    for n, t in (('FZ4', forms13.FZ4), ('FZ5', FZ5)):
        b = asm(t); print(n, len(b), 'bytes'); print(cyc.report(b, ()))
    open('sim/p/w_fz5.fp', 'wb').write(asm(FZ5))
    for half in (0, 1):
        for fr in (1, 2, 3):
            r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/post/sim && ./rsxsim ../../../../logs/snap/frame%d/frame.cmd -t 3 %s -fp 75cc4e6cb5b92047=p/w_fz5.fp' % (fr, '-half8 1' if half else '')], stdin=subprocess.DEVNULL, capture_output=True); t = r.stdout.decode('utf8', 'replace')
            print('half floats' if half else 'exact', 'frame', fr, [l[:150] for l in t.split('\n') if 'differ' in l or 'RESULT' in l])
