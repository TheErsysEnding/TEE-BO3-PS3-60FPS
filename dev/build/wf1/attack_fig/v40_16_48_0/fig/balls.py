"""makes the assembler function .balls (fig/balls.S): ray against a list of balls, eight at a time"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from sched import *
D = '@BO3@/build/wf1/r2_rays/fig/'
def sub(s, **k): return [re.sub(r'\{(\w+)\}', lambda q: k[q.group(1)], x.strip()) for x in s.strip().split('\n') if x.strip()]
# constants: v0 v1 v2 = point P of the ray next to the figure, v3 v4 v5 = direction, v6 v7 = way back to the start and on to the end, v8 = 2^-19, v9 = -0.0, v10 = all far away
SETUP = """
 lvlx %s0,0,r3
 lvrx %s1,r8,r3
 lvlx %e0,0,r4
 lvrx %e1,r8,r4
 lvx %T,r8,r5
 vspltisw %m1,-1
 vspltisw %i1,1
 vspltisw %zero,0
 vslw v9,%m1,%m1
 vor v10,%m1,%m1
 vcfsx %one,%i1,0
 vcfsx %half,%i1,1
 vcfsx v8,%i1,19
 vor %S,%s0,%s1
 vor %E,%e0,%e1
 vsubfp %R,%E,%S
 vsubfp %t,%T,%S
 vmaddfp %L,%R,%R,v9
 vspltw %L0,%L,0
 vspltw %L1,%L,1
 vspltw %L2,%L,2
 vaddfp %h,%L0,%L1
 vaddfp %H,%h,%L2
 vrsqrtefp %I,%H
 vmaddfp %HI,%H,%I,v9
 vmaddfp %I2,%I,%half,v9
 vnmsubfp %e,%HI,%I,%one
 vmaddfp %J,%e,%I2,%I
 vmaddfp %N,%R,%J,v9
 vmaddfp %len,%H,%J,v9
 vspltw v3,%N,0
 vspltw v4,%N,1
 vspltw v5,%N,2
 vspltw %t0,%t,0
 vspltw %t1,%t,1
 vspltw %t2,%t,2
 vmaddfp %p1,%t0,v3,v9
 vmaddfp %p2,%t1,v4,%p1
 vmaddfp %p3,%t2,v5,%p2
 vmaxfp %q1,%p3,%zero
 vminfp %q,%q1,%len
 vmaddfp %P,%N,%q,%S
 vspltw v0,%P,0
 vspltw v1,%P,1
 vspltw v2,%P,2
 vsubfp v6,%zero,%q
 vsubfp v7,%len,%q"""
BODY = """
 lvx %a0{n},r5,{b0}
 lvx %a1{n},r5,{b1}
 lvx %a2{n},r5,{b2}
 lvx %a3{n},r5,{b3}
 vmrghw %p{n},%a0{n},%a2{n}
 vmrghw %q{n},%a1{n},%a3{n}
 vmrglw %r{n},%a0{n},%a2{n}
 vmrglw %s{n},%a1{n},%a3{n}
 vmrghw %qx{n},%p{n},%q{n}
 vmrglw %qy{n},%p{n},%q{n}
 vmrghw %qz{n},%r{n},%s{n}
 vmrglw %qw{n},%r{n},%s{n}
 lvx %ox{n},0,{g}
 lvx %oy{n},r8,{g}
 lvx %oz{n},r9,{g}
 vmaddfp %u1{n},%qw{n},%ox{n},v9
 vmaddfp %v1{n},%qw{n},%oy{n},v9
 vmaddfp %w1{n},%qw{n},%oz{n},v9
 vmaddfp %u2{n},%qy{n},%oz{n},%u1{n}
 vmaddfp %v2{n},%qz{n},%ox{n},%v1{n}
 vmaddfp %w2{n},%qx{n},%oy{n},%w1{n}
 vnmsubfp %u{n},%qz{n},%oy{n},%u2{n}
 vnmsubfp %v{n},%qx{n},%oz{n},%v2{n}
 vnmsubfp %w{n},%qy{n},%ox{n},%w2{n}
 vmaddfp %c1{n},%qy{n},%w{n},v9
 vmaddfp %d1{n},%qz{n},%u{n},v9
 vmaddfp %e1{n},%qx{n},%v{n},v9
 vnmsubfp %c2{n},%qz{n},%v{n},%c1{n}
 vnmsubfp %d2{n},%qx{n},%w{n},%d1{n}
 vnmsubfp %e2{n},%qy{n},%u{n},%e1{n}
 lvx %b0{n},r11,{b0}
 lvx %b1{n},r11,{b1}
 lvx %b2{n},r11,{b2}
 lvx %b3{n},r11,{b3}
 vmrghw %P{n},%b0{n},%b2{n}
 vmrghw %Q{n},%b1{n},%b3{n}
 vmrglw %R{n},%b0{n},%b2{n}
 vmrglw %S{n},%b1{n},%b3{n}
 vmrghw %tx{n},%P{n},%Q{n}
 vmrglw %ty{n},%P{n},%Q{n}
 vmrghw %tz{n},%R{n},%S{n}
 vmrglw %sc{n},%R{n},%S{n}
 lvx %Ox{n},0,{g}
 lvx %Oy{n},r8,{g}
 lvx %Oz{n},r9,{g}
 vsubfp %fx{n},%tx{n},v0
 vsubfp %fy{n},%ty{n},v1
 vsubfp %fz{n},%tz{n},v2
 vmaddfp %gx{n},%sc{n},%c2{n},%Ox{n}
 vmaddfp %gy{n},%sc{n},%d2{n},%Oy{n}
 vmaddfp %gz{n},%sc{n},%e2{n},%Oz{n}
 vaddfp %cx{n},%fx{n},%gx{n}
 vaddfp %cy{n},%fy{n},%gy{n}
 vaddfp %cz{n},%fz{n},%gz{n}
 vmaddfp %m1{n},%cx{n},v3,v9
 vmaddfp %l1{n},%cx{n},%cx{n},v9
 vmaddfp %m2{n},%cy{n},v4,%m1{n}
 vmaddfp %l2{n},%cy{n},%cy{n},%l1{n}
 vmaddfp %m{n},%cz{n},v5,%m2{n}
 vmaddfp %l{n},%cz{n},%cz{n},%l2{n}
 vmaxfp %k1{n},%m{n},v6
 vminfp %k{n},%k1{n},v7
 vaddfp %h1{n},%m{n},%m{n}
 vsubfp %h{n},%h1{n},%k{n}
 vnmsubfp %L{n},%l{n},v8,%l{n}
 vnmsubfp %D{n},%k{n},%h{n},%L{n}
 lvx %lim{n},r10,{g}
 vcmpgtfp %F{n},%D{n},%lim{n}
 stvx %F{n},{o},r7"""
if __name__ == '__main__':
    LOADS = ['lhz r%d,%d(r6)' % (24 + i, 2 * i) for i in range(8)]
    st, c0 = schedule(sub(SETUP), ['v%d' % i for i in range(11, 32)], 1, 'setup')
    a = sub(BODY, n='A', b0='r24', b1='r25', b2='r26', b3='r27', g='r12', o='0'); b = sub(BODY, n='B', b0='r28', b1='r29', b2='r30', b3='r31', g='r4', o='r8')
    lp, c1 = schedule(a + b + ['vand %A,%FA,%FB', 'vand v10,v10,%A'], ['v%d' % i for i in range(11, 32)], 1, 'eight balls')
    sv = [(14 + i, -192 + 16 * i) for i in range(0)]; o = ['# made by balls.py', ' .align 4', ' .globl .balls', '.balls:                        # r3, r4 start and end of the ray, r5 bones, r6 list (per round 8 * u16 32 * bone, address of the balls), r7 results (one word per ball, 0 = touched), r8 rounds -> r3 = 0: nothing touched']
    o += [' li 0,-%d; stvx %d,1,0' % (16 * (i + 1), 20 + i) for i in range(12)]; o += [' std %d,%d(1)' % (24 + i, -200 - 8 * i) for i in range(8)]
    o += [' mtctr 8; li 8,16; li 9,32; li 10,48; addi 11,5,16; lwz 12,16(6); addi 6,6,20'] + [num('lhz r%d,%d(r6)' % (24 + i, 2 * i - 20)) for i in range(8)] + [num(x) for x in st] + [' addi 4,12,64']
    o += ['1:'] + [num(x) for x in lp] + [num('lhz r%d,%d(r6)' % (24 + i, 2 * i)) for i in range(8)] + [' lwz 12,16(6); addi 7,7,32; addi 6,6,20; addi 4,12,64', ' bdnz 1b', ' vspltisw 0,-1', ' vcmpequw. 0,10,0', ' li 3,1', ' bc 4,24,2f', ' li 3,0', '2:']
    o += [' li 0,-%d; lvx %d,1,0' % (16 * (i + 1), 20 + i) for i in range(12)]; o += [' ld %d,%d(1)' % (24 + i, -200 - 8 * i) for i in range(8)] + [' blr']
    open(D + 'balls.S', 'w', newline='\n').write('\n'.join(o) + '\n'); print('setup %d, eight balls %d cycles' % (c0, c1))
