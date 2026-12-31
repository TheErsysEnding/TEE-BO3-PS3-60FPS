"""Writes tpl.bin (template of version 19 + known bone parts, little endian) for the native tests"""
import sys, json, struct; sys.path[:0] = ['@BO3@/src/patch', '@BO3@/src']
import mkpatch; K = json.load(open('@BO3@/src/patch/known.json')); t = mkpatch.template(); assert len(t) == 184
open('@BO3@/build/wf2/attack_vp/tpl.bin', 'wb').write(struct.pack('<%dI' % (len(t) + len(K) + 1), *t, *K, 0)); print(len(K), 'known bone parts')
