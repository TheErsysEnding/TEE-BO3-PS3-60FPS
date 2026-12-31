"""mkcmp.py bo3zmt35s [...] : live file that compares the author's shadow part, which is built into that version, with the corrected one of attack_shadow (same live addresses da0000 / 2c9e900): part/live_<build>/part.json; words 1 = the corrected one, words 0 = the built-in one.
Old words are read out of build/<build>.elf; the header of the built-in part is read out of its first two instructions."""
import sys, os, json, struct
sys.path.insert(0,'@BO3@/src/layout'); from seg import off
P='@BO3@/build/wf2/attack_shadow/part/'
for B in sys.argv[1:]:
    E=open('@BO3@/build/%s.elf'%B,'rb').read(); g=lambda a: struct.unpack_from('>I',E,off(E,a))[0]; w=g(0x40f8cc); assert w>>26==18 and w&3==1,'%08x'%w
    t=0x40f8cc+((w&0x3fffffc)^0x2000000)-0x2000000; c=[g(t+4*i) for i in range(4)]; assert c[0]>>16==0x3d20 and c[1]>>16==0x3929,[hex(x) for x in c]; sx=lambda v:(v&0xffff^0x8000)-0x8000; H=((c[0]&0xffff)<<16)+sx(c[1]); assert c[2]>>16==0x3c60 and c[3]>>16==0x8063,[hex(x) for x in c]; SW=((c[2]&0xffff)<<16)+sx(c[3]); assert g(SW)==1,'%x is not its switch'%SW
    assert not any(E[off(E,0xda0000):off(E,0xda0000)+0x3600]) or B.endswith('s'),'da0000 is not free'
    J=json.load(open(P+'live/part.json'))
    for k,p in J['parts'].items():
        for x in p['places']: x[1]='%08x'%g(int(x[0],16))
    J['note']=('ONLY for %s, whose built-in shadow part is the author\'s version: comparison of that one (words 0) with the corrected version of attack_shadow (words 1), same live addresses. Commands: code %x 0; wait 300; words 1; wait 100; w32 2c9e980 1; wait 3000   (the built-in one is switched off first, because an SPE may still hold its program for a while; the switch of the new one is 0 after loading; 24 pictures until the memory is free, 1 to 2 s until the lists are made; the command pools begin at the same place in both versions, so nothing is written over in between). '
     'Switch of the new one: w32 2c9e980 1 / 0, counters: r32 2c9e900 20 (32 words). Way back to the built-in one: w32 2c9e980 0; wait 300; w32 %x 0; words 0; wait 100; code %x 1; wait 3000   (without "w32 %x 0" the built-in one finds the mark of the new one in its memory, takes it for the game\'s data and gives up for good: state 9, harmless, but without lists)'%(B,SW,H+8,SW,H+8))
    J['variants']={'0':[],'1':['cut','ways']}; d=P+'live_%s/'%B; os.makedirs(d,exist_ok=True); json.dump(J,open(d+'part.json','w',newline='\n'),indent=1); print(d+'part.json','built-in part: cut_pool %x, header %x'%(t,H))
