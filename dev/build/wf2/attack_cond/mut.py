"""mut.py: puts one mistake at a time into count2.S and looks whether chk.py finds it (the check must be able to see every kind of mistake)"""
import subprocess, os, sys, struct
sys.dont_write_bytecode = True; A = '@BO3@/build/wf2/attack_cond/'; S = open(A + 'count2.S', encoding='utf8').read(); E = dict(os.environ, PYTHONIOENCODING='utf8', MSYS_NO_PATHCONV='1')
M = [('depth function not put back', 'd', '0x41800,0,0x40a6c,0x204', '0x41800,0,0x40a6c,0x206'), ('counts with GREATER like the author', 'd', '0x417c8,1,0x40a6c,0x206', '0x417c8,1,0x40a6c,0x204'),
     ('no check of the culling', 'dl', 'andi    $14,$14,0x1b\n        ceqi    $15,$15,PLAIN\n        ceqi    $14,$14,0x11', 'andi    $14,$14,0x3\n        ceqi    $15,$15,PLAIN\n        ceqi    $14,$14,1'), ('no check of the alpha test', 'l', 'andi    $14,$14,0x1b\n        ceqi    $15,$15,PLAIN\n        ceqi    $14,$14,0x11', 'andi    $14,$14,0x18\n        ceqi    $15,$15,PLAIN\n        ceqi    $14,$14,0x10'),
     ('light pass uses the next record', 'l', 'a       $13,$13,INDEX ', 'shli    $13,$13,1 '),
     ('condition not taken back', 'l', '        lqr     $12,K_ALWAYS\n#endif\n        brsl    $28,out4', '        lqr     $12,K_CLEAR\n#endif\n        brsl    $28,out4'),
     ('counter cleared behind the draw', 'd', '        brsl    $28,out4\n        brsl    $0,DRAW\n        cwd     $9,4($1)', '        brsl    $0,DRAW\n        brsl    $28,out4\n        cwd     $9,4($1)'),
     ('range filled only half', 'd', 'il      $6,16\n', 'il      $6,8\n'), ('numbers of the other picture', 'd', 'mpyi    $25,$25,384', 'mpyi    $25,$25,383'), ('block address one short', 'd', 'shlqbyi $12,$12,6', 'shlqbyi $12,$12,5')]
def sh(c): return subprocess.run(c, stdin=subprocess.DEVNULL, capture_output=True, text=True, env=E)
N = 0
for k, (name, who, a, b) in enumerate(M):
    if len(sys.argv) > 1 and str(k) not in sys.argv[1:]: continue
    assert S.count(a) >= 1, name; T = S.replace(a, b); open(A + 'out/mut.S', 'w', encoding='utf8', newline='\n').write(T)
    r = sh(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/attack_cond/build.sh', 'out/mut.S', 'out/mobj'])
    if 'rror' in r.stderr: print(name, 'does not build:', r.stderr[:300]); continue
    r = sh([sys.executable, A + 'mk.py', 'one', 'obj=out/mobj', 'tag=x'])
    # both jobs are built (unchanged pieces come from the store); run the two lists on both snapshots
    r = sh(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_cond/run; O=../out/o; M=@BO3_WSL@/logs/snap; for s in "r20 1b7e510 39d7000c" "fire 1b7ef40 39d4000c"; do set -- $s; VIEW=$2 /tmp/ac/Dmx $M/$1/mem.bin $O/Dmx_$1_$2_29.bin 29 | tail -1; VIEW=$2 POKE=$3=1 /tmp/ac/Lmx $M/$1/mem.bin $O/Lmx_$1_$2_2.bin 2 | tail -1; done'])
    q = sh([sys.executable, A + 'chk.py', 'Dmx' if 'd' in who else 'Dm', 'Lmx' if 'l' in who else 'Lm']); N += q.returncode != 0
    print('%d %-45s %s' % (k, name, 'FOUND: ' + q.stdout.split('NOT RIGHT:')[-1].strip().split('\n')[0][:150] if q.returncode else 'not found: ' + q.stdout.strip()[:300])); sys.stdout.flush()
print('found', N)
