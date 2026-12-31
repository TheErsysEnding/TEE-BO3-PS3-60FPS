# builds the test copy of the converter with two hooks: sh combo.sh SOURCE NAME
set -e
sed -e 's/^u32 vp_regen(u32 \*B, u32 nw, const u32 \*T)/u32 T_FORCE, T_HIT[17], T_KIND;\nu32 vp_regen(u32 *B, u32 nw, const u32 *T)/' -e 's/if (i == T\[0\]) return 0;/if (i == T[0]) return 0; T_HIT[r] = i + 1;/' -e 's/if (s.br != (kind == 2)) return 0;/if (s.br != (kind == 2)) return 0; T_KIND = kind; if (T_FORCE) f = T_FORCE;/' $1 > combo_$2.c
grep -c "T_HIT\[r\]\|T_FORCE) f\|T_FORCE, T_HIT" combo_$2.c
gcc -O2 -w -c -o combo_$2.o combo_$2.c
g++ -O2 -Wall -Wno-misleading-indentation -Wno-format-overflow -Wno-format-truncation -Wno-unused-function -o combo_$2 combo.cpp combo_$2.o -lquadmath
