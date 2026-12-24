import collections,collections.abc,sys
for n in ['MutableSequence','MutableMapping','Iterable','Mapping','Sequence']: setattr(collections,n,getattr(collections.abc,n))
import numpy as np, soundfile as sf
for a,b in [('float',float),('int',int),('bool',bool),('object',object)]:
    if not hasattr(np,a): setattr(np,a,b)
from madmom.features.onsets import CNNOnsetProcessor
P=CNNOnsetProcessor()
for f in sys.argv[1:]:
    act=P(f'wav/{f}.wav'); np.save(f'on_{f}.npy',np.asarray(act,'f4'))
    pk=[i for i in range(2,len(act)-2) if act[i]>.4 and act[i]==act[i-2:i+3].max()]
    print(f,len(act)/100,len(pk))
