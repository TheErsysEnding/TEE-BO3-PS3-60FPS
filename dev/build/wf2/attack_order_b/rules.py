"""rules.py [source cull.c] [target]: my corrections of the culling program as exact text replacements, they fit on the author's cull.c and on attack_order_a's (he changes other functions). rules(text) -> new text.
(1) camera(): the last row of the matrix (c375) is calculated like the drawing job does it for the vertex programs, bones() adds it (before: left out). (2) limits of the picture and of the back side rule grow with the size of the
numbers in the matrix (far away from the middle of the world, zoom), because the weapon is drawn with its own matrix whose last row differs in the last places. (3) model(): flag 100 of a surface = its corners lie at an address of their own (the drawing job reads +32 as an address then, r_draw_lit a18c -> 1ae48): such a surface keeps the list of the game."""
import sys, os
L = [
 ('#define MARK 0x0c0a11edu\n', '#define MARK 0x0c0a11edu\n#ifndef SMALL\n#define SMALL __attribute__((noinline, optimize("Os")))\n#endif\n'),
 ('static vf *corners(vf *o,', 'static __attribute__((noinline)) vf *corners(vf *o,'), ('static u32 triangles(const u8 *ip,', 'static __attribute__((noinline)) u32 triangles(const u8 *ip,'),
 ('static void model(u32 ents,', 'static SMALL void model(u32 ents,'),
 ('s->on = (a & p & w) >> 31 && (U(x + 20) & 0x83) == 0x83 && ', 's->on = (a & p & w) >> 31 && (U(x + 20) & 0x183) == 0x83 && '),      # 80 = bones, 1 and 2 = packed corners of 16 bytes, 100 = corners at an address of their own (+32 is no offset then)
 ('static vf cam[5]; static vu allout;', 'static vf cam[5], lim; static vu allout;'),
 ('    vf a = spu_mul(S(cam[0], cam[0], perm), sc), b = spu_mul(S(cam[1], cam[1], perm), sc), c = spu_mul(S(cam[2], cam[2], perm), sc); vf *o = PM;\n',
  '    vf a = spu_mul(S(cam[0], cam[0], perm), sc), b = spu_mul(S(cam[1], cam[1], perm), sc), c = spu_mul(S(cam[2], cam[2], perm), sc), t = spu_mul(S(cam[3], cam[3], perm), sc); vf *o = PM;\n'),
 ('        o[3] = spu_madd(c, S(z, z, s3), spu_madd(b, S(y, y, s3), spu_mul(a, S(x, x, s3))));\n', '        o[3] = spu_add(spu_madd(c, S(z, z, s3), spu_madd(b, S(y, y, s3), spu_mul(a, S(x, x, s3)))), t);\n'),
 ('{ const vf tx = spu_splats(K == 1 ? 4.8f : 1224.f), ty = spu_splats(K == 1 ? 3.6f : 918.f), nr = spu_splats(K == 1 ? 4.f : 1020.f); \\\n',
  '{ const vf l_ = K == 1 ? lim : spu_mul(lim, spu_splats(255.f)), tx = S(l_, l_, s0), ty = S(l_, l_, s1), nr = S(l_, l_, s2); \\\n'),
 ('static void camera(void) { dma(cam, base0 + CAMERA, 80, 1, GET); done(1 << 1); }\n', '''/* The camera of the lists. (1) Its last row becomes the one the vertex programs get (c375): the drawing job calculates it as matrix times eye, in these steps, cut off after 24 bits. It should be 0, 0, near, 0, but it is wrong by some
 * units in the last place of numbers as large as the eye's coordinates, and the chip adds that to every corner (1 pixel * w at 8000 units from the middle of the world, 8 at 65000). The empty asm line keeps the compiler from
 * making one step out of two. (2) The arms and the weapon have a matrix of their own (same picture, other near plane), its last row is wrong by other units. So the limits grow with the size of the numbers:
 * lim = { 1.2 n, 0.9 n, n } with n = 4 or sum / 2^19: outside means 1 + lim / w pixels beside the picture, a back side counts only behind w = n (so the difference of two corners stays far below 1/8 pixel). */
static SMALL void camera(void) {
    const vf ab = (vf)spu_splats(0x7fffffffu), k1 = { 480.f / 524288, 360.f / 524288, 0.f, 0.f }, k2 = { 1.2f, .9f, 1.f, 0.f }, four = spu_splats(4.f); const vb s0 = SPL(0), s1 = SPL(1), s2 = SPL(2); vf e, z, p, q;
    dma(cam, base0 + CAMERA, 80, 1, GET); done(1 << 1); e = cam[4]; z = S(e, e, s2); p = spu_mul(S(e, e, s0), cam[0]); q = spu_mul(S(e, e, s1), cam[1]); __asm__("" : "+r"(q));
    cam[3] = spu_add(spu_madd(z, cam[2], p), spu_add(q, cam[3])); z = spu_mul(z, cam[2]); p = spu_mul(spu_add(spu_and(p, ab), spu_add(spu_and(q, ab), spu_and(z, ab))), k1);
    q = S(p, p, s1); p = S(p, p, s0); p = spu_sel(p, q, spu_cmpgt(q, p)); p = spu_sel(four, p, spu_cmpgt(p, four)); lim = spu_mul(p, k2);
}
'''),
]
def rules(t, name=''):
    for a, b in L: assert t.count(a) == 1, (name, t.count(a), a[:120]); t = t.replace(a, b)
    return t
if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/wf2/attack_order_b/base/cull/cull.c'; dst = sys.argv[2] if len(sys.argv) > 2 else '@BO3@/build/wf2/attack_order_b/cull/cull.c'
    t = rules(open(src, encoding='utf8', newline='').read(), src); assert '\r' not in t; open(dst, 'w', encoding='utf8', newline='\n').write(t); print('written', dst, len(t))
