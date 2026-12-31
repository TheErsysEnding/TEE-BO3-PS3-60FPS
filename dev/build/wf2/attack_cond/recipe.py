"""recipe.py: does the lead's merge script take my small recipe part as it is?  mkall.make with its output folder turned to my own folder (nothing is written into build/live), then the lead's test 'no word twice' together with all other parts of all18.json"""
import sys, os, json, collections, shutil; sys.path.insert(0, '@BO3@/src'); A = '@BO3@/build/wf2/attack_cond/'; sys.argv = ['x']; import mkall
shutil.rmtree(A + 'join', ignore_errors=True); os.makedirs(A + 'join'); mkall.L = A + 'join/'
C = mkall.make(['mask@' + A + 'part_cd.json'], name='t'); print('groups', C['groups'], {n: (p['files'][0].split('/')[-1], p['defs'], p['zero'], p['places']) for n, p in C['parts'].items()})
J = json.load(open('@BO3@/build/live/all18.json')); J['parts'].pop('mask_mask'); W = [w for w in J['words'] if w[0] != '3cec20']; J['parts'].update(C['parts']); n = collections.Counter(a for q in J['parts'].values() for a, o, w in q['places']); n.update(w[0] for w in W); print('parts', len(J['parts']), 'places', len(n), 'twice:', [a for a, k in n.items() if k > 1])
J['words'] = W; J['variants'] = {'0': [], '1': list(J['parts'])}; json.dump(J, open(A + 'join/all.json', 'w', newline='\n'), indent=1)
