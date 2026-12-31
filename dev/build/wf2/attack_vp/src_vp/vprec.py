"""Our own calculation steps for the vertex programs of the figures, models and walls: every line is one operation with named values, each component is
written once. gen.py picks the lines that the wanted outputs need, fills vector and scalar slots together and gives out registers.
Column 1: * always, S fixed model (object matrix), K figure (bone rows in R0..R2, object matrix = shift only).   'v = X (cond) <- old' = conditional write into the same register."""
LIT = {465: (1.4426949, 1.0, 0.0, 9.99999975e-05), 466: (0.0009765625, 0.0, 0.001953125, 0.0999755859375), 467: (3.0, 0.5, 0.03125, 0.1)}   # c467.w = 32 in programs with baked light
OPS = '''
* L.xyz     MAD v.pos.xyzx, c392.w, c392.xyzx
S w1        MUL L.y, c377
S w2        MAD L.x, c376, w1
S w3        MAD L.z, c378, w2
S P         ADD c379, w3
K p.x       DPH L.xyzx, bone0
K p.y       DPH L.xyzx, bone1
K p.z       DPH L.xyzx, bone2
K P.xyz     ADD p.xyzx, c379.xyzx
* h1        MUL P.y, c373
* h2        MAD P.x, c372, h1
* h3        MAD P.z, c374, h2
S H         MAD P.w, c375, h3
K H         ADD h3, c375
S n1.xyz    MUL v.nrm.y, c377.xyzx
S n2.xyz    MAD v.nrm.x, c376.xyzx, n1.xyzx
S n3.xyz    MAD v.nrm.z, c378.xyzx, n2.xyzx
K n3.x      DP3 v.nrm.xyzx, bone0.xyzx
K n3.y      DP3 v.nrm.xyzx, bone1.xyzx
K n3.z      DP3 v.nrm.xyzx, bone2.xyzx
* nn.x      DP3 n3.xyzx, n3.xyzx
* nn.y      RSQ nn.x
* N.xyz     MUL nn.y, n3.xyzx
S t1.xyz    MUL v.t2.y, c377.xyzx
S t2.xyz    MAD v.t2.x, c376.xyzx, t1.xyzx
S t3.xyz    MAD v.t2.z, c378.xyzx, t2.xyzx
K t3.x      DP3 v.t2.xyzx, bone0.xyzx
K t3.y      DP3 v.t2.xyzx, bone1.xyzx
K t3.z      DP3 v.t2.xyzx, bone2.xyzx
* nn.z      DP3 t3.xyzx, t3.xyzx
* nn.w      RSQ nn.z
* T.xyz     MUL nn.w, t3.xyzx
* b1.xyz    MUL N.zxyz, T.yzxy
* b2.xyz    MAD N.yzxy, T.zxyz, -b1.xyzx
* b1.w      SSG v.pos.w
* B.xyz     MUL b2.xyzx, b1.w
* f1.x      DP3 P.xyzx, P.xyzx
* f1.y      RSQ f1.x
* f2.x      MAD P.z, c437.w, c437.x
* f2.y      MUL P.z, c437.w
* f3        MAD f2.x, c465.xyzy, c465.zywz
* CC.xy     SLT f3.wzzz, |f2.xyyy|
* f3.y      EX2 f3.x (NE.x)
* f4.x      ADD f3.y, -c438.x
* f4.y      RCP f2.y
* f4.z      MUL f4.x, f4.y
* f4.z      MOV_sat c438.x (EQ.y)
* f5.x      MUL f4.z, c437.y
* f1.z      RCP f1.y
* f5.y      MAD f5.x, f1.z, c437.z
* f5.z      EX2 f5.y
* f6.x      DP3 P.xyzx, c439.xyzx
* f6.y      MUL f6.x, f1.y
* f6.z      MAD_sat f6.y, c441.y, c441.x
* f7        MAD -f6.z, c436, c436
* f8        MAD f6.z, c440, f7
* F.xyz     MUL f8.xyzx, c467.z
* f5.w      ADD_sat c465.y, -f5.z
* F.w       MAD -f5.w, f8.w, c465.y
* q.xyz     MUL N.xzyx, N.zyxx
* s.xyz     MUL N.xyzx, N.xyzx
* q.w       ADD s.x, -s.y
* a1.x      DPH N.xyzx, c382
* a1.y      DPH N.xyzx, c405
* a2.x      DP4 q, c383
* a2.y      DP4 q, c406
* a3.xy     ADD a1.xyxx, a2.xyxx
* a4.x      MAD s.z, c381.w, a3.x
* a4.y      MAD s.z, c404.w, a3.y
* u1.xyz    MUL a4.x, c381.xyzx
* v1.xyz    MUL a4.y, c404.xyzx
* u2.xyz    MAX u1.xyzx, c466.w
* v2.xyz    MAX v1.xyzx, c466.w
* v3.x      RCP v2.x
* v3.y      RCP v2.y
* v3.z      RCP v2.z
* A.xyz     MUL u2.xyzx, v3.xyzx
* l1.xyz    MUL v.t1.xyzx, v.t1.xyzx
* l2.xyz    MUL l1.xyzx, c467.w
* u3.x      RCP u2.x
* u3.y      RCP u2.y
* u3.z      RCP u2.z
* D.zw      MUL l2.xxxy, u3.xxxy
* E.xyz     MUL l2.xyzx, v3.xyzx
* E.w       MUL l2.z, u3.z
* m1        MUL P.y, c397
* m2        MAD P.x, c396, m1
* m3        MAD P.z, c398, m2
S M         MAD P.w, c399, m3
K M         ADD m3, c399
S g1.xyz    MUL w3.xyzx, c467.w
K g1.xyz    MUL p.xyzx, c467.w
* G.xyz     FRC g1.xyzx
'''
# what an output can be: (register, components) from a named value, an input or a constant
OUTS = {'HPOS': 'H', 'TEX1': 'N.xyz', 'TEX2': 'B.xyz', 'TEX3': 'T.xyz', 'TEX5': 'P.xyz', 'COL1': 'F', 'TEX4': 'M', 'TEX6': 'A.xyz', 'TEX8': 'G.xyz'}
