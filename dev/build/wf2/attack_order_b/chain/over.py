"""over.py rec step..: where are pixels shaded that are not needed: per step the sums of shaded / ideal / visible by blend state, and the draws with the largest difference"""
import sys, json, collections
rec=sys.argv[1]; j=json.load(open('@BO3@/build/wf2/sim/'+('stat.json' if rec=='frame2' else 'stat3.json'))); c={n:i for i,n in enumerate(j['cols'])}
for st in map(int,sys.argv[2:]):
    D=[d for d in j['draws'] if d[c['step']]==st]; T=collections.defaultdict(collections.Counter)
    for d in D:
        for k in (d[c['blend']],'all'):
            q=T[k]; q['n']+=1; q['shaded k']+=4*d[c['shadedq']]/1000; q['ideal k']+=4*d[c['idealq']]/1000; q['visible k']+=d[c['visible']]/1000; q['written k']+=d[c['written']]/1000; q['killed k']+=d[c['killed']]/1000; q['fp Mio']+=d[c['fpinst']]*4*d[c['shadedq']]/1e6; q['waste Mio']+=d[c['fpinst']]*4*(d[c['shadedq']]-d[c['idealq']])/1e6
    print(rec,'step',st); [print('   ',k,{a:round(b,1) for a,b in q.items()}) for k,q in T.items()]
    D.sort(key=lambda d:-(d[c['shadedq']]-d[c['idealq']])*d[c['fpinst']])
    for d in D[:14]: print('      draw',d[c['draw']],'tri',d[c['tri']],'shaded',4*d[c['shadedq']],'ideal',4*d[c['idealq']],'visible',d[c['visible']],'written',d[c['written']],'killed',d[c['killed']],'fp',d[c['fp']],d[c['fpinst']],'blend',d[c['blend']],'state',d[c['state']],'box',d[c['x0']:c['y1']+1] if 0 else (d[c['x0']],d[c['y0']],d[c['x1']],d[c['y1']]))
