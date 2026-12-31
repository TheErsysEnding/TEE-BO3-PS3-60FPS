"""joinall.py: copy of the lead's newest complete config with my part.json in place of beweg, mask and the seven words; written into my own folder join/, built offline with partlive.py (no console)"""
import json, os, sys, shutil
A = '@BO3@/build/wf2/attack_cond/'; F = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/live/all18.json'; J = json.load(open(F)); M = json.load(open(A + 'part.json')); shutil.rmtree(A + 'join', ignore_errors=True); os.makedirs(A + 'join')
print('other keys', {k: (v if len(str(v)) < 80 else len(v)) for k, v in J.items() if k not in ('parts', 'variants')}); print('files there', os.path.exists('@BO3@/' + J['parts']['mask_mask']['files'][0]))
mine = {q[0] for p in M['parts'].values() for q in p['places']}; gone = [n for n in J['parts'] if n.startswith('beweg_') or n == 'mask_mask' or n.startswith('words')]; old = {q[0] for n in gone for q in J['parts'][n]['places']}
print('taken out', gone, 'words in the config', len(J.get('words', [])), '| places of mine that were not there before', sorted(mine - old - {q[0] for q in J.get('words', [])})); 
for n in gone: J['parts'].pop(n)
J['words'] = [q for q in J.get('words', []) if q[0] not in mine]; print('words left', J['words'])
two = [(n, q[0]) for n, p in J['parts'].items() for q in p.get('places', []) if q[0] in mine]; print('places of other parts that are mine too:', two)
for n, p in M['parts'].items(): J['parts']['ac_' + n] = p
J['variants'] = {'0': [], '1': list(J['parts'])}; json.dump(J, open(A + 'join/all.json', 'w', newline='\n'), indent=1); print(len(J['parts']), 'parts')
