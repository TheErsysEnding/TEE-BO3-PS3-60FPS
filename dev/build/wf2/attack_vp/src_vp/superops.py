"""Our own calculation steps for the vertex programs (figures, models, walls, rain). One line = one operation: variants (S fixed model or wall, K figure, * both; D = figure with the position by DPH, E = figure with the position calculated exactly as the game does it, every rounding the same), result, operation, @features for a result that is an output.
Features = what an output of a program can be; a program is the sum of the lines its features need. Literals lie in c368..c370 (nobody else uses them)."""
F32 = lambda x: x
LIT = {'S': {368: (1.4426949, 1.0, 0.0, 9.99999975e-05), 369: (32.0, 0.0999755859375, 0.03125, 0.1)},
       'K': {368: (1.4426949, 1.0, 0.0, 9.99999975e-05), 369: (3.0, 0.5, 0.03125, 0.1), 370: (0.0009765625, 0.0, 0.001953125, 0.0999755859375)},
       'R': {368: (0.0, 0.5, 0.0, 0.0)}}
OPS = '''
* L.xyz     MAD v.pos.xyzx, c392.w, c392.xyzx
S w1        MUL L.y, c377
S w2        MAD L.x, c376, w1
S w3        MAD L.z, c378, w2
S P         ADD c379, w3
D p.x       DPH L.xyzx, bone0
D p.y       DPH L.xyzx, bone1
D p.z       DPH L.xyzx, bone2
D P.xyz     ADD p.xyzx, c379.xyzx
E x01.x        MUL L.y, bone0.y
E x02.x        MAD L.x, bone0.x, x01.x
E x03.x        MAD L.z, bone0.z, x02.x
E p.x       ADD bone0.w, x03.x
E x11.y        MUL L.y, bone1.y
E x12.y        MAD L.x, bone1.x, x11.y
E x13.y        MAD L.z, bone1.z, x12.y
E p.y       ADD bone1.w, x13.y
E x21.z        MUL L.y, bone2.y
E x22.z        MAD L.x, bone2.x, x21.z
E x23.z        MAD L.z, bone2.z, x22.z
E p.z       ADD bone2.w, x23.z
E P.xyz     ADD c379.xyzx, p.xyzx
* h1        MUL P.y, c373
* h2        MAD P.x, c372, h1
* h3        MAD P.z, c374, h2
S HPOS      MAD P.w, c375, h3                     @H
D HPOS      ADD h3, c375                          @H
E HPOS      ADD c375, h3                          @H
S n1.xyz    MUL v.nrm.y, c377.xyzx
S n2.xyz    MAD v.nrm.x, c376.xyzx, n1.xyzx
S n3.xyz    MAD v.nrm.z, c378.xyzx, n2.xyzx
K n3.x      DP3 v.nrm.xyzx, bone0.xyzx
K n3.y      DP3 v.nrm.xyzx, bone1.xyzx
K n3.z      DP3 v.nrm.xyzx, bone2.xyzx
* nn.x      DP3 n3.xyzx, n3.xyzx
* nn.y      RSQ nn.x
* N.xyz     MUL nn.y, n3.xyzx
* TEX1.xyz  MOV N.xyzx                            @N
S z0        MAD P.w, c375, h3
D z0        ADD h3, c375
E z0        ADD c375, h3
* HPOS.xyw  MOV z0.xyyw                           @HZ
* z1.x      DP3_sat -N.xyzx, c402.xyzx
* z1.y      ADD c393.y, -c393.x
* z1.z      MAX z0.w, c393.w
* z1.w      MAD z1.x, z1.y, c393.x
* z2.x      ADD z1.z, z1.w
* z2.z      RCP z2.x
* z2.y      MUL z1.z, z2.z
* HPOS.z    MUL z0.z, z2.y                        @HZ
S t1.xyz    MUL v.t2.y, c377.xyzx
S t2.xyz    MAD v.t2.x, c376.xyzx, t1.xyzx
S t3.xyz    MAD v.t2.z, c378.xyzx, t2.xyzx
K t3.x      DP3 v.t2.xyzx, bone0.xyzx
K t3.y      DP3 v.t2.xyzx, bone1.xyzx
K t3.z      DP3 v.t2.xyzx, bone2.xyzx
* tn.x      DP3 t3.xyzx, t3.xyzx
* tn.y      RSQ tn.x
* T.xyz     MUL tn.y, t3.xyzx
* TEX3.xyz  MOV T.xyzx                            @T
* b1.xyz    MUL N.zxyz, T.yzxy
* b2.xyz    MAD N.yzxy, T.zxyz, -b1.xyzx
* b3.x      SSG v.pos.w
* TEX2.xyz  MUL b2.xyzx, b3.x                     @B
* TEX5.xyz  MOV P.xyzx                            @P
* f1.x      DP3 P.xyzx, P.xyzx
* f1.y      RSQ f1.x
* f2.x      MAD P.z, c437.w, c437.x
* f2.y      MUL P.z, c437.w
* f3        MAD f2.x, c368.xyzy, c368.zywz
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
* COL1.xyz  MUL f8.xyzx, c369.z                   @F
* f5.w      ADD_sat c368.y, -f5.z
* COL1.w    MAD -f5.w, f8.w, c368.y               @F
* q.xyz     MUL N.xzyx, N.zyxx
* s.xyz     MUL N.xyzx, N.xyzx
* q.w       ADD s.x, -s.y
* a1.x      DPH N.xyzx, c382
* a1.y      DPH N.xyzx, c405
* a2.x      DP4 q, c383
* a2.y      DP4 q, c406
* a3.x      ADD a1.x, a2.x
* a3.y      ADD a1.y, a2.y
* a4.x      MAD s.z, c381.w, a3.x
* a4.y      MAD s.z, c404.w, a3.y
* u1.xyz    MUL a4.x, c381.xyzx
* v1.xyz    MUL a4.y, c404.xyzx
K u2.xyz    MAX u1.xyzx, c370.w
K v2.xyz    MAX v1.xyzx, c370.w
S u2.xyz    MAX u1.xyzx, c369.y
S v2.xyz    MAX v1.xyzx, c369.y
* v3.x      RCP v2.x
* v3.y      RCP v2.y
* v3.z      RCP v2.z
* TEX6.xyz  MUL u2.xyzx, v3.xyzx                  @A
* TEX6.xyz  MOV v3.xyzx                           @V
S l1.xyz    MUL v.t1.xyzx, v.t1.xyzx
S l2.xyz    MUL l1.xyzx, c369.x
S u3.x      RCP u2.x
S u3.y      RCP u2.y
S u3.z      RCP u2.z
S TEX0.zw   MUL l2.xxxy, u3.xxxy                  @D
S TEX6.xyz  MUL l2.xyzx, v3.xyzx                  @D
S TEX6.w    MUL l2.z, u3.z                        @D
* m1        MUL P.y, c397
* m2        MAD P.x, c396, m1
* m3        MAD P.z, c398, m2
S TEX4      MAD P.w, c399, m3                     @M
K TEX4      ADD m3, c399                          @M
S g1.xyz    MUL w3.xyzx, c369.w
K g1.xyz    MUL p.xyzx, c369.w
* TEX8.xyz  FRC g1.xyzx                           @G
* g3.x      MOV c369.w
* g2.xyz    MUL c379.xyzx, g3.x
* TEX8.xyz  FRC g2.xyzx                           @GO
* g4.xyz    MUL c392.xyzx, g3.x
* TEX8.xyz  FRC g4.xyzx                           @GL
* COL0      MOV v.col0                            @C
* COL0      MOV c368.y                            @C1
* COL0.xyz  MUL v.col0.xyzx, v.col0.xyzx          @C2
* COL0.w    MOV v.col0.w                          @C2
* COL0.xyz  MOV v.col0.xyzx                       @CA
* COL0.w    MOV c467.x                            @CA
* TEX0.xy   MOV v.t0.xyxx                         @U
* TEX0.zw   MOV v.t1.xxxy                         @U1
* TEX7      MOV c380                              @X
* TEX7.xyz  MOV c380.xyzx                         @XT
* TEX7.w    MOV v.t1.w                            @XT
* PSZ       MOV c368.z                            @Z0
'''
RAIN = '''
* TEX0.xy   MOV v.t0.xyxx                         @U
* P1        MUL v.pos.y, c377
* e1.xy     ADD v.t0.xyxx, -c368.y
* P2        MAD v.pos.x, c376, P1
* o1.xy     MUL e1.y, c388.zwzz
* P3        MAD v.pos.z, c378, P2
* o2.xy     MAD e1.x, c388.xyxx, o1.xyxx
* P4        ADD c379, P3
* P5        MAD o2.x, c400, P4
* P6        MAD o2.y, c401, P5
* r1.xyz    MUL v.pos.y, c397.xyzx
* h1        MUL P6.y, c373
* r2.xyz    MAD v.pos.x, c396.xyzx, r1.xyzx
* h2        MAD P6.x, c372, h1
* r3.xyz    MAD v.pos.z, c398.xyzx, r2.xyzx
* h3        MAD P6.z, c374, h2
* TEX1.xyz  ADD c399.xyzx, r3.xyzx                @R1
* HPOS      MAD P6.w, c375, h3                    @H
'''
