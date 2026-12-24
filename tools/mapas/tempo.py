import collections,collections.abc,sys,json
for n in ['MutableSequence','MutableMapping','Iterable','Mapping','Sequence']: setattr(collections,n,getattr(collections.abc,n))
import numpy as np
for a,b in [('float',float),('int',int),('bool',bool),('object',object)]:
    if not hasattr(np,a): setattr(np,a,b)
from madmom.features.downbeats import RNNDownBeatProcessor, DBNDownBeatTrackingProcessor
from madmom.audio.chroma import DeepChromaProcessor
from madmom.features.chords import DeepChromaChordRecognitionProcessor, CNNChordFeatureProcessor, CRFChordRecognitionProcessor
s=sys.argv[1]; f=f'wav/{s}_mix.wav'
bpb={'blues':[3,4,6],'forro':[2,4]}.get(s,[4])
act=RNNDownBeatProcessor()(f)
b=DBNDownBeatTrackingProcessor(beats_per_bar=bpb,fps=100,transition_lambda=100)(act)
ch=CRFChordRecognitionProcessor()(CNNChordFeatureProcessor()(f))
json.dump(dict(batidas=b.tolist(),acordes=[[float(x[0]),float(x[1]),str(x[2])] for x in ch]),open(f'tempo_{s}.json','w'))
d=np.diff(b[:,0]); print(s,'bpm %.1f'%(60/np.median(d)),'dp %.3f'%d.std(),'compasso',int(b[:,1].max()),len(b),'acordes',len(ch)); print(' '.join(f'{x[0]:.1f}:{x[2]}' for x in ch)[:700])
