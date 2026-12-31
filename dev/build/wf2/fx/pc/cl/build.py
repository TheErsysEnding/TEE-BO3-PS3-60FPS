import sys; sys.path.insert(0,'@BO3@/src'); import cload
D='@BO3@/build/wf2/fx/pc/cl/'
def build(at=0xd42000,work=0x2c9ed00,out='fxcloud'): return cload.build([D+'cloud.S',D+'cloud.c'],at,['CLW=0x%x'%work],out)
if __name__=='__main__': b,s=build(); print(len(b),{k:hex(v) for k,v in s.items() if 'cld' in k})
