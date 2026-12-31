#!/bin/sh
# rec20all.sh out [more keys of mkall.py ...]   (WORDS=file.json: more data / code words that change for good, [[address, old, new], ...]): every part that is meant for version 20, newest corrected files (see rec20.sh); writes build/live/<out>.json (with the two physics words and 96 instead of 64 KB of stack for the two PPE helper threads: attack_render's ent needs 14 KB more in job 43dcfc, 58.6 of 64 KB would have been used)
W=@BO3@/build/wf1; O=$1; shift
sh rec20.sh $O server leaf_srv attack_leaf_hud leaf_sys:lock,jobadd,find,weap,dvar attack_fire:pose,hit,name,stat script@$W/attack_script/new/part.json attack_render:loops,ent move attack_leaf_mem:floor,sincos,atan2,memcpy,memmove,snap_server,snap_client,snap_release,queue,simplex $W/attack_sound/sound_fixed.json "$@" || exit 1
python - $O "$WORDS" <<'PY'
import json,sys,collections; p='@BO3@/build/live/%s.json'%sys.argv[1]; J=json.load(open(p,encoding='utf8')); J['words']=[["e13894","00000000","00e46850"],["e138c4","00000000","00e46850"],["e36314","00010000","00018000"],["e3631c","00010000","00018000"]]+(json.load(open(sys.argv[2])) if len(sys.argv)>2 and sys.argv[2] else []); A=collections.Counter(a for q in J['parts'].values() for a,o,w in q['places']); A.update(w[0] for w in J['words']); assert max(A.values())==1,[a for a,n in A.items() if n>1]
json.dump(J,open(p,'w',encoding='utf8',newline='\n'),indent=1); print(len(J['parts']),'parts',len(A),'places')
PY
