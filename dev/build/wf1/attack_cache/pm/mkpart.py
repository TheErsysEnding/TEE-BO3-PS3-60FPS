"""mkpart.py: the changes in the kernel of the job queue as build parts (words in place, no code in the program) -> part_kernel.json: pm_read (measured, goes in), pm_k1, pm_k2 (each behind the one before)"""
import json, steps
code,P,s,b=steps.make(); H=lambda L:[['%x'%a,'%08x'%o,'%08x'%w] for a,o,w in L]
C={'note':'r2_server: polling of idle SPEs in the kernel of the job queue (image b0a100, local store a00). pm_read alone, + pm_k1, + pm_k1 + pm_k2','at':'d3ed00','work':'2c9b900','variants':{'0':[],'1':['pm_read'],'2':['pm_read','pm_k1'],'3':['pm_read','pm_k1','pm_k2']},
 'parts':{'pm_read':{'files':[],'places':H(P['pmread'])},'pm_k1':{'files':[],'places':H(code+P['k1'])},'pm_k2':{'files':[],'places':H(P['k2'])}}}
json.dump(C,open('part_kernel.json','w',newline='\n'),indent=1); print({k:len(v['places']) for k,v in C['parts'].items()})
