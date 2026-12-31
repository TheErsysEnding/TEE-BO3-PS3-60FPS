#!/bin/sh
# rec20.sh out [key[:parts] ...]: the parts of version 20 as one config (build/live/<out>.json), corrected files of the checkers instead of those of the authors.
# proven and measured first; further keys behind the name are added (parts of agents that are still being checked)
export BUILD=${BUILD:-bo3zm19s}; O=$1; shift
python mkall.py $O attack_scene_a:post,anim scene:area,copy leaf_draw attack_leaf_draw:texprio leaf_trace:box,start attack_leaf_trace_b:anim,mark,upd,time prefetch attack_leaf_fig attack_server:anim "$@" out=leaf_draw_texprio,server_anim,fire_leaf,fire_clear,render_gc,render_zbar,render_late,scene_clear || exit 1
# the fire parts are always on: without SWITCH and STAT they need no switch word (until 19:33 they were loaded switched off)
python - $O <<'PY'
import sys,json; p='@BO3@/build/live/%s.json'%sys.argv[1]; J=json.load(open(p,encoding='utf8')); n=0
for k,q in J['parts'].items():
    if k.startswith(('fire_','attack_fire_')):
        for d in ('SWITCH','STAT'): n+=q.get('defs',{}).pop(d,None) is not None
        q.pop('final',None)                                     # WORK is a place in the work memory here, no switch: as "final" it would become a constant in front of the code (attack_fire, 19:56)
json.dump(J,open(p,'w',encoding='utf8',newline='\n'),indent=1); print('fire: %d switches removed'%n)
PY
