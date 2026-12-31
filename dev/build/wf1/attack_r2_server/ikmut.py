import sys, os, time; D = '@BO3@/build/wf1/attack_r2_server/'; sys.path[:0] = [D]; import ikt
S = open(D + 'final/ik.S', encoding='utf8').read()
MU = {'entity 1024 allowed': (' cmplwi 0,4,1024', ' cmplwi 0,4,1025'), 'flag 128 not looked at': (' andi. 0,5,128', ' andi. 0,5,0'), 'server flag not looked at': (' andi. 10,5,1    ', ' andi. 10,5,0    '), 'client sign not looked at': (' blt 6,1f', ' nop'),
 'first call not looked at': (' beq 1,8f                      # the very first call', ' nop'), 'type 18: 33 instead of 32': (' cmpwi 0,9,32\n', ' cmpwi 0,9,33\n'), 'client type not looked at': (' bne 0,8f\n lwz 9,672(10)', ' lwz 9,672(10)'), 'server word +472 not looked at': (' cmpwi 0,9,0\n beq 0,8f\n7:', ' cmpwi 0,9,0\n7:'),
 'server type not looked at': (' bne 1,8f\n cmpwi 0,9,0', ' cmpwi 0,9,0'), 'no state': (' beq 0,8f                      # none yet', ' nop'), 'state not in use': (' extsh 11,11\n beq 0,8f\n', ' extsh 11,11\n'), 'no decision yet': (' beq 0,8f                      # no decision yet', ' nop'),
 'time <= instead of <': (' blt 1,8f                      # time', ' ble 1,8f                      # time'), 'time unsigned': (' cmpw 1,0,9\n or 11', ' cmplw 1,0,9\n or 11'), 'time > instead of <': (' blt 1,8f                      # time', ' bgt 1,8f                      # time'), 'state of another object': (' bne 6,8f                      # the state', ' nop                           # the state'),
 'client of the state': (' or 11,11,12\n', ' nop\n'), 'wrong flag in the answer': (' rlwinm 3,5,28,31,31', ' rlwinm 3,5,29,31,31'), 'player himself: other entity': (' addi 10,11,6712', ' addi 10,11,6716'), 'player seen through another one': (' andi. 12,12,6', ' andi. 12,12,2'), 'client table one further': (' rlwinm 12,7,2,0,29', ' li 12,4')}
for n, (a, b) in MU.items():
    if len(sys.argv) > 1 and not any(x in n for x in sys.argv[1:]): continue
    assert S.count(a) == 1, (n, S.count(a)); p = D + 't/ikm.S'; open(p, 'w', newline='\n').write(S.replace(a, b)); r = {}
    for sd, sn in ((1, 'fire'), (3, 'r20c')):
        try: c, bad = ikt.run(p, sd, 2, sn, say=False)
        except Exception as e: c, bad = {}, 'stopped: ' + str(e)[:60]
        r[sn] = bad
        if bad: break
    print('%-36s %s %s' % (n, 'FOUND' if any(r.values()) else 'not found', r), flush=True)
