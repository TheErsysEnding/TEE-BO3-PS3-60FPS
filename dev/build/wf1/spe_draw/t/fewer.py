import sys, json; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/t'); from pick import *
K={p:{int(x,16) for x in v} for p,v in json.load(open(D+'t/pick.json')).items()}
for p in ('r_draw_depth','r_draw_lit','r_draw_lit_bsp','r_draw_lit_static_model'):
    print(p,'today',run(p,set()),' '.join('%dx%d: %d'%(ns,w,run(p,K[p],ns,w)) for ns,w in ((4,4),(2,4),(1,8),(1,4),(4,2),(3,3),(1,9),(4,3))))
