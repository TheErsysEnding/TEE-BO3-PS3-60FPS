"""teesum.py file [from s] [to s]: averages of a match which TEE plays: only time in the match with a drawn scene, without loading, pause and menu"""
import sys; A=sys.argv[1:]; sys.path.insert(0,'@BO3@/src'); sys.argv=['tee.py',A[0]]
import tee
lo,hi=(int(A[1]) if len(A)>1 else 0),(int(A[2]) if len(A)>2 else 10**9)
R=[r for r in tee.R if lo<=r['t']<=hi and r['srv']>2.0 and r['szene']>12.0 and r['fps']>5 and r['mx']<100]
n=len(R); F=sorted(r['fps'] for r in R); ms=sum(1000/r['fps'] for r in R)/n
print('%d Abschnitte zu 5 s = %.1f min | Schnitt %.1f FPS | Haelfte der Zeit ueber %.1f | schwaechster Abschnitt %.1f, bester %.1f | ab 58 FPS: %d %% der Zeit, unter 50: %d %% | laengstes Bild %.0f ms'%(n,n*5.5/60,1000/ms,F[n//2],F[0],F[-1],100*sum(f>=58 for f in F)/n,100*sum(f<50 for f in F)/n,max(r['mx'] for r in R)))
