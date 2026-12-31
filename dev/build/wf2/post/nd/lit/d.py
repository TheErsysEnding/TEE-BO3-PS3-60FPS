import pickle, sys
T=pickle.load(open('@BO3@/build/wf2/post/nd/lit/lit35.pkl','rb')); a,b=int(sys.argv[1],16),int(sys.argv[2],16); print('\n'.join('%x: %s'%(x,T[x]) for x in range(a,b,4) if x in T))
