"""tee.py file: course of a match which TEE plays, from the log of the measuring tool (5 s per line)"""
import sys,re; sys.stdout.reconfigure(encoding='utf8',errors='replace')
t=open(sys.argv[1],encoding='latin1').read().replace('\r',''); B=re.split(r'(?m)^=== ',t)[1:]; g=lambda p,b,k=1:(lambda m:float(m[k]) if m else 0.0)(re.search(p,b))
R=[]
for b in B:
    r=dict(t=g(r't=(\d+)s',b),fps=g(r'FPS ([\d.]+)',b),mn=g(r'min ([\d.]+)',b),mx=g(r'max ([\d.]+)',b),main=g(r'P\s+([\d.]+)\s+[\d.]+\s+[\d.]+ Main\s+\S+\s+\S+ Com_Frame',b),szene=g(r'P\s+([\d.]+)\s+[\d.]+\s+[\d.]+ Main\s+\S+\s+\S+ Szene',b),
           rend=g(r'P\s+([\d.]+)\s+[\d.]+\s+[\d.]+ Render\s+\S+\s+\S+ RB_ExecuteFrame',b),srv=g(r'P\s+([\d.]+)\s+[\d.]+\s+[\d.]+ Server\s+\S+\s+\S+ G_RunFrame',b),leer=g(r'Befehlspuffer leer\s+([\d.]+)',b),spe=g(r'SPE belegt ([\d.]+)',b)); R.append(r)
if __name__=='__main__':
    print('   t   FPS  laengstes  Hauptthread  Szene  Zeichenthread  Server   Chip wartet auf Befehle  SPEs')
    for r in R: print('%4d  %5.1f  %7.1f    %6.1f    %6.1f    %6.1f      %6.1f      %5.1f %%             %.1f'%(r['t'],r['fps'],r['mx'],r['main'],r['szene'],r['rend'],r['srv'],r['leer'],r['spe']))
