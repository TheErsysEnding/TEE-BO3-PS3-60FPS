"""mkw.py name [flags]: new images of the four world programs (same size as before)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/ents'); import mk
D = '@BO3@/build/wf1/spe_ents/world/'; mk.setdir(D); S = '@BO3@/build/wf1/r2_waitdraw/spe/'
P = dict(
 r_add_bsp=dict(src=(('bsp.c', '-O2'),), holes=[(0x4ab0, 0x50a4), (0x40f8, 0x41d8), (0x71b0, 0x7230)], sect=['*(.text.entry) *(.text.a) *(.text.exit)', '*(.text.b)', '*(.rodata*) *(.data*) *(.text.c)'], entry={0x509c: 'n_entry'}, keep=dict(old_get=0x76c8, old_wait=0x7170, old_cull=0x61c8, old_flush=0x48d0, old_tail=0x50a4), cend=0x8c00),
 r_add_bsp_sun=dict(src=(('sun.c', '-O2'),), holes=[(0x4b28, 0x5178)], sect=['*(.text.entry) *(.text.a) *(.text.exit) . = ALIGN(16); *(.rodata*) *(.data*)'], entry={0x4b28: 'n_entry'}, keep=dict(old_flush=0x4a08), cend=0x7e00),
)
STUB = dict(r_add_bsp=40, r_add_bsp_sun=4 * (1 + 11 + 17 + 7))
def check(n, k, sym):                                                          # the loop follows its entry directly; no register above r107; no use of the stack but patterns
    import subprocess, re; T = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'; top = 0; im = open(D + n + '.bin', 'rb').read(); g = im[sym['n_entry'] + STUB[n] - 0x4000:sym['n_loop'] - 0x4000]; assert len(g) < 16 and all(g[i:i + 4] in (b'\x40\x20\0\0', b'\0\x20\0\0') for i in range(0, len(g), 4)), 'the loop does not follow its entry'
    for l in subprocess.run([T + 'objdump.exe', '-d', D + n + '.elf'], capture_output=True, text=True, encoding='latin1').stdout.split('\n'):
        q = l.split('\t')
        if len(q) < 4: continue
        a = int(q[0].strip().rstrip(':'), 16)
        if sym['n_loop'] <= a < sym['n_exit']:
            r = [int(x) for x in re.findall(r'\$(\d+)', q[3])]; top = max([top] + [x for x in r if x < 127])
            if 1 in r and not q[2].startswith('c'): print('USE OF THE STACK', l)
    print('highest register', top); assert top <= 107
if __name__ == '__main__':
    n = sys.argv[1]; k = dict(P[n]); sym = mk.build(tuple(k.pop('flags', ())) + tuple(sys.argv[2:]), out=n, old=S + n + '.bin', **k); print({a: '%x' % v for a, v in sorted(sym.items(), key=lambda x: x[1])}); check(n, k, sym)
