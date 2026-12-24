import collections,collections.abc,json
for n in ['MutableSequence','MutableMapping','Iterable','Mapping','Sequence']: setattr(collections,n,getattr(collections.abc,n))
import numpy as np
for a,b in [('float',float),('int',int),('bool',bool),('object',object)]:
    if not hasattr(np,a): setattr(np,a,b)
from madmom.features.downbeats import *
b=DBNDownBeatTrackingProcessor(beats_per_bar=[4],fps=100,transition_lambda=300,min_bpm=60,max_bpm=125)(np.load('/tmp/act_chiko.npy'))
o=[]
for i in range(len(b)):
    p=int(b[i,1]); o.append([b[i,0],{1:1,2:3,3:1,4:3}[p]])
    if i+1<len(b): o.append([(b[i,0]+b[i+1,0])/2,{1:2,2:4,3:2,4:4}[p]])
d=json.load(open('tempo_chiko.json')); d['batidas']=o; json.dump(d,open('tempo_chiko.json','w')); print(len(o))
