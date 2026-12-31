"""makes map/map.S: way of a ray through the map (59a8a8 with 59a510, 59a328, 5a1e04, 599f18 and the box tests of 5999c8 and 595574) as one function with a stack of its own"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from sched import *
D = '@BO3@/build/wf1/r2_rays/map/'
def ops(s, **k): return [re.sub(r'\{(\w+)\}', lambda q: str(k[q.group(1)]), x.strip()) for x in s.strip().split('\n') if x.strip()]
# constants while a leaf is worked on: v19 start, v18 way D, v17 |D|, v16 D.yzx, v15 |D|.yzx, v14/v13 smaller/larger end of the way, v12 half size of the body, v11 order yzx, v10 0.5, v9 -0.0
FULL = """
 vsubfp %u{n},{lo},%mx{n}
 vsubfp %w{n},%mn{n},{hi}
 vmaxfp %m{n},%u{n},%w{n}
 vaddfp %cs{n},%mx{n},%mn{n}
 vsubfp %hs{n},%mx{n},%mn{n}
 vcmpgtfp %g{n},v9,%m{n}
 vmaddfp %c{n},%cs{n},v10,v9
 vmaddfp %h{n},%hs{n},v10,v9
 vsubfp %r{n},v19,%c{n}
 vperm %hy{n},%h{n},%h{n},v11
 vperm %ry{n},%r{n},%r{n},v11
 vmaddfp %p1{n},%h{n},v15,v9
 vmaddfp %p2{n},%hy{n},v17,v9
 vmaddfp %p3{n},%r{n},v16,v9
 vmaddfp %p4{n},%ry{n},v18,v9
 vaddfp %s1{n},%p1{n},%p2{n}
 vsubfp %s2{n},%p3{n},%p4{n}
 vandc %s3{n},%s2{n},v9
 vsubfp %s{n},%s1{n},%s3{n}
 vcmpgefp %q{n},%s{n},v9
 vand %ok{n},%g{n},%q{n}"""
PAIR = ops("""
 lvx %a0,0,r17
 lvx %b0,r8,r17
 lvx %a1,0,r18
 lvx %b1,r8,r18
 vaddfp %mx0,%b0,v12
 vsubfp %mn0,%a0,v12
 vaddfp %mx1,%b1,v12
 vsubfp %mn1,%a1,v12""") + ops(FULL, n=0, lo='v14', hi='v13') + ops(FULL, n=1, lo='v14', hi='v13') + ops("""
 lvx %pk,r7,r24
 vperm v8,%ok0,%ok1,%pk""")
LEAF = ops("""
 lvlx %a,r5,r23
 lvrx %a2,r6,r23
 lvlx %b,r7,r23
 lvrx %b2,r8,r23
 lvx %h64,r9,r31
 lvlx %f0,r5,r30
 vor %mi,%a,%a2
 vor %ma,%b,%b2
 vspltw %f,%f0,0
 vmaddfp %P,v18,%f,v19
 vsubfp %mn0,%mi,%h64
 vaddfp %mx0,%ma,%h64
 vminfp %lo,%P,v19
 vmaxfp %hi,%P,v19""") + ops(FULL, n=0, lo='%lo', hi='%hi') + ops("""
 lvx %zz,r10,r24
 vperm v8,%ok0,%ok0,%zz""")
END = '\n vspltisw 0,-1\n vcmpequw. 0,8,0'                  # v8 = what was found, all ones = touched
def block(o, regs, name): return '\n'.join(num(l) for l in schedule(o, regs, 1, name)[0]) + END
FREE = ['v%d' % i for i in range(8)]
T = open(D + 'map.txt', encoding='utf8').read()
T = T.replace('@PAIR@', block(PAIR, FREE + ['v20', 'v21', 'v22', 'v23'], 'pair')).replace('@LEAF@', block(LEAF, FREE + ['v20', 'v21', 'v22', 'v23'], 'leaf'))
open(D + 'map.S', 'w', encoding='utf8', newline='\n').write(T)
