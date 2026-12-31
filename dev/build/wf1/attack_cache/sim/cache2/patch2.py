"""patch2.py (cache2) [ext address]: changed words of entity_offload_spu for the memory of lines -> img.bin (whole changed image), ov.bin (table for the simulator), words.json"""
import sys, json, struct, subprocess, os
H = '@BO3@/build/wf1/attack_cache/sim/'; D = H + 'cache2/'; sys.path.insert(0, H)
RD = {0x1f518: 'm8', 0x1f5a0: 'm16', 0x1f640: 'm32', 0x1f6d8: 'm32'}
BL = {0x12e28, 0x1304c, 0x12d80, 0x12d98, 0x12d68, 0xbb78, 0xbb90, 0x183b4, 0x183cc, 0x16850, 0x16930, 0x1a230}
CO = {0x6b9c, 0x6bb4, 0x6c44, 0x6c58, 0x13024, 0x14334, 0x1433c, 0x1895c, 0x15978, 0x1598c, 0x15594, 0x19378, 0x197c8, 0x9c44, 0x1a50c, 0x8934, 0x8bd8, 0x8e3c, 0x9850, 0x9048, 0x9548, 0x7d5c, 0x7d68, 0x7d74, 0x7d80, 0x7d8c, 0x113ac}
HOOK = {0x20bcc: 'lock', 0x1f36c: 'drop1', 0x1f3f4: 'drop1', 0x1f494: 'drop1', 0x20980: 'drop1', 0x21900: 'dropx', 0x2006c: 'dropn', 0x1fd20: 'dropn', 0x1febc: 'dropn', 0x202fc: 'dropn',
        **{a: 'flush' for a in (0x204c0, 0x20600, 0x2069c, 0x20754, 0x20810, 0x208c8, 0x20a40, 0x20b18, 0x20c9c, 0x20d04, 0x20d6c, 0x1f2f4)}}
PL = {0x12688, 0x12750, 0x12928, 0x1296c, 0x12a5c, 0x12d68, 0x12d80, 0x12d98, 0x12e28, 0x1304c}             # read the tree of the scene while lock 111 is held
def sym():
    S = {}
    for l in open(D + 'sym.txt'):
        a, k, n = l.split(); S.setdefault(n, int(a, 16))
    return S
def build(mode='v2', ext=0xd84400, asm=1):
    import spuisa as I
    if asm:
        r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf1/attack_cache/sim/cache2/mk.sh', '%#x' % ext], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
        if r.returncode or 'rror' in r.stderr: print(r.stdout[-500:], r.stderr); sys.exit('assembler')
    S = sym(); img = bytearray(open(H + 'spe_entity_offload_spu.bin', 'rb').read()); C = I.load(H + 'spe_entity_offload_spu.bin', 0x4000)
    seen = {int(k, 16) for k in json.load(open(H + 'sites.json'))}             # return addresses of the read places that ran in the snapshots
    OV = {}; sites = {}; w32 = lambda a: struct.unpack('>I', img[a - 0x4000:a - 0x3ffc])[0]
    for a in sorted(C):
        w, mn, ops = C[a]
        if mn != 'brsl' or (w & 127): continue
        t = a + 4 * I.sx(w >> 7 & 0xffff, 16); r = a + 4
        if t in RD and r in seen:
            n = RD[t]
            if r in PL: n = n.replace('m', 'p')
            OV[a] = S[n]; sites[a] = n
        elif t == 0x1fb48 and r in BL and mode != 'v1': n = 'pblk' if r in PL else 'mblk'; OV[a] = S[n]; sites[a] = n
        elif t == 0x210f0: OV[a] = S['await']; sites[a] = 'await'
    miss = seen - {a + 4 for a in sites}; other = {r for r in miss if I.C[r - 4][1] != 'brsl' or (r - 4 + 4 * I.sx(I.C[r - 4][0] >> 7 & 0xffff, 16)) not in (0x1f770,)}
    for a in sorted(C):                                                        # hints in front of the changed calls
        w, mn, ops = C[a]
        if mn == 'hbrr':
            b = a + 4 * ((w >> 23 & 3) << 7 | w & 127) - (0x800 if w >> 24 & 1 else 0); 
            if b in sites: OV[a] = OV[b]
    for a, n in HOOK.items(): assert C[a][1] == 'heqi', hex(a); OV[a] = S[n]
    OV[0x4004] = S['boot']; W = {}
    for a, t in OV.items():
        mn = C[a][1]; i = t - a >> 2; assert -32768 <= i < 32768, hex(a)
        if mn == 'hbrr': W[a] = w32(a) & ~(0xffff << 7) | (i & 0xffff) << 7
        else: W[a] = 0x33000000 | (i & 0xffff) << 7 | (0 if mn == 'brsl' else 79 if a == 0x4004 else 2)
    boot = open(D + 'boot.bin', 'rb').read(); assert len(boot) <= 0x1f6d8 - 0x1f640, len(boot)
    for i in range(0, len(boot), 4): W[0x1f640 + i] = struct.unpack('>I', boot[i:i + 4])[0]
    for a, w in W.items(): img[a - 0x4000:a - 0x3ffc] = struct.pack('>I', w)
    open(D + 'img.bin', 'wb').write(img); ov = [0] * 0x10000
    for a, t in OV.items(): ov[a >> 2] = t
    open(D + 'ov.bin', 'wb').write(struct.pack('<65536I', *ov)); json.dump({'%x' % a: ['%08x' % struct.unpack('>I', open(H + 'spe_entity_offload_spu.bin', 'rb').read()[a - 0x4000:a - 0x3ffc])[0], '%08x' % w] for a, w in sorted(W.items())}, open(D + 'words.json', 'w', newline='\n'), indent=0)
    return dict(sites=sites, OV=OV, W=W, S=S, miss=other, C=C, img=bytes(img))
def check(B):
    """decode the changed image again: every changed word must be what the table for the simulator says"""
    import spuisa as I
    old = B['C'].copy(); N = I.load(D + 'img.bin', 0x4000); bad = 0; n = 0
    for a in sorted(N):
        if N[a][0] == old[a][0]: 
            if a in B['OV'] and not 0x1f640 <= a < 0x1f6d8: print('not changed', hex(a)); bad += 1
            continue
        n += 1
        if 0x1f640 <= a < 0x1f6d8: continue
        w, mn, ops = N[a]; t = a + 4 * I.sx(w >> 7 & 0xffff, 16)
        if t != B['OV'].get(a): print('wrong target', hex(a), hex(t)); bad += 1
        if old[a][1] == 'hbrr':
            if mn != 'hbrr' or (w ^ old[a][0]) & ~(0xffff << 7): print('hint', hex(a)); bad += 1
        elif mn != 'brsl' or (w & 127) != (0 if old[a][1] == 'brsl' else 79 if a == 0x4004 else 2): print('call', hex(a), mn, ops); bad += 1
    print('changed words', n, 'wrong', bad); I.C.update(old); return bad
if __name__ == '__main__':
    B = build(sys.argv[1] if len(sys.argv) > 1 else 'v2', int(sys.argv[2], 16) if len(sys.argv) > 2 else 0xd84400); check(B)
    import collections
    print(collections.Counter(B['sites'].values()), 'hints', sum(1 for a in B['OV'] if B['C'][a][1] == 'hbrr'), 'read places without change', [hex(x) for x in sorted(B['miss'])])
    print({k: hex(v) for k, v in B['S'].items() if k in ('m8', 'm16', 'm32', 'c8', 'c32', 'mblk', 'drop1', 'dropn', 'flush', 'await', 'boot', '_end', 'EXT_SIZE')})
