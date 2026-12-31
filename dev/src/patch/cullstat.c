typedef unsigned int u32; typedef struct { u32 calls, planes, out, n[20], at[20]; } st; 
#define S ((st *)WORK)
static u32 done(st *s, int n, int i, int out) { s->calls++; s->planes += i + out; s->n[n < 19 ? n : 19]++; if (out) { s->out++; s->at[i < 19 ? i : 19]++; } return out; }
static float ze(void) { volatile u32 v = 0; return *(volatile float *)&v; }
u32 c_sphere(const float *c, u32 x, const float *p, int n, double r) { int i; float z = ze(), rr = (float)r; for (i = 0; i < n; i++, p += 5) { float a = c[1] * p[1]; a = p[0] * c[0] + a; a = p[2] * c[2] + a; a = a + p[3]; a = a + rr; if (!(a > z)) return done(S, n, i, 1); } return done(S, n, i, 0); }
u32 c_box(const float *lo, const float *hi, const float *p, int n) { int i; float z = ze(); for (i = 0; i < n; i++, p += 5) { float a = p[0] * (p[0] >= z ? hi[0] : lo[0]) + p[3]; a = p[1] * (p[1] >= z ? hi[1] : lo[1]) + a; a = p[2] * (p[2] >= z ? hi[2] : lo[2]) + a; if (!(a > z)) return done(S + 1, n, i, 1); } return done(S + 1, n, i, 0); }
