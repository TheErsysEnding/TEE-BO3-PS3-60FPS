"""pixdbg.py seed runs [job= tab=]: as pix.py, but prints the sprites with lost pixels in detail (geometry, table, margin, where the pixels are)"""
import sys, re
src = open('@BO3@/build/wf2/attack_sprite/pix.py', encoding='utf8').read()
a = "            if st[1] or st[5] or st[7]: worst.append("; assert src.count(a) == 1
src = src.replace(a, """            if st[1] or st[7] or st[6] > float(OPT.get('over', '1e9')):
                P = np.frombuffer(x, '>f4').reshape(4, 10)[:, :3].astype(float); N_ = np.frombuffer(y, '>f4').reshape(4, 10)[:, :3].astype(float); U_ = (P[2] - P[1]) / 2; V_ = (P[0] - P[1]) / 2; cc = (P[0] + P[2]) / 2; D_ = cc - O; z_ = D_ @ F; uf, vf = U_ @ F, V_ @ F; ss = abs(uf) + abs(vf)
                uv0 = half(np.frombuffer(x, '>u2').reshape(4, 20)[:, 10:14].astype(np.int64)); uv1 = half(np.frombuffer(y, '>u2').reshape(4, 20)[:, 10:14].astype(np.int64)); wd = uv0[2, 0] - uv0[1, 0]; ht = uv0[0, 1] - uv0[1, 1]; cutt = [(uv1[1, 0] - uv0[1, 0]) / wd * 128, (uv0[2, 0] - uv1[2, 0]) / wd * 128, (uv1[1, 1] - uv0[1, 1]) / ht * 128, (uv0[0, 1] - uv1[0, 1]) / ht * 128]
                T_, off_, lw_, lh_, mi_ = TX[im]; Mo = np.zeros((2, 8, 3)); Mn = np.zeros((2, 8, 3)); oo = np.array([tri(c[0][0], c[0][1], 0, 1, 2, Mo[0]), tri(c[0][0], c[0][1], 2, 3, 0, Mo[1])]); on = np.array([tri(c[1][0], c[1][1], 0, 1, 2, Mn[0]), tri(c[1][0], c[1][1], 2, 3, 0, Mn[1])]); aa = np.zeros(2); bb = np.zeros(2); R_ = []
                for yy in range(Hh):
                    for xx in range(W):
                        if value(Mo, oo, xx, yy, T_, off_, lw_, lh_, mi_, aa) and max(aa) * (X[0, 4] & 255) / 255 >= .5 and not value(Mn, on, xx, yy, T_, off_, lw_, lh_, mi_, bb) and edge(Mo, oo, xx, yy) >= .002:
                            for q_ in range(2):
                                if Mo[q_][:3] @ [xx + .5, yy + .5, 1] @ [1, 1, 1] > 0 and min(Mo[q_][:3] @ [xx + .5, yy + .5, 1]) >= 0: ww = Mo[q_][7] @ [xx + .5, yy + .5, 1]; R_.append((xx, yy, round((Mo[q_][3] @ [xx + .5, yy + .5, 1] / ww - uv0[1, 0]) / wd * 128, 2), round((Mo[q_][4] @ [xx + .5, yy + .5, 1] / ww - uv0[1, 1]) / ht * 128, 2), [round(float(v_), 1) for v_ in aa], 'outline %.4f' % edge(Mo, oo, xx, yy))); break
                e_ = tab[d]; print('LOST', kind, S.cs(S.u32(im), 60), hex(d), 'picture', lw_[0], lh_[0], 'levels', mi_, 'grid', S.rd(d + 0xc0, 2).hex(), 'cell wd %.4f ht %.4f' % (wd, ht), 'soft', X[0, 9] >> 8 & 255, 'alpha', X[0, 4] & 255, 'z %.2f s %.3f |U| %.3f |V| %.3f' % (z_, ss, np.linalg.norm(U_), np.linalg.norm(V_)), 'cut l r t b in 1/128:', [round(v_, 2) for v_ in cutt], 'word %x' % e_[1], 'entries', e_[0][:8], 'pixels (x y u v in 1/128, alphas):', len(R_), R_[:4])
            if st[1] or st[5] or st[7]: worst.append(""")
exec(compile(src, 'pix.py', 'exec'))
