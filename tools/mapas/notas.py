import sys,logging; logging.disable(logging.CRITICAL)
import numpy as np, pickle
from basic_pitch import ICASSP_2022_MODEL_PATH
from basic_pitch.inference import predict, Model
M=Model(ICASSP_2022_MODEL_PATH)
for f in sys.argv[1:]:
    out,_,ev=predict(f'wav/{f}.wav',M,onset_threshold=0.4,frame_threshold=0.25,minimum_note_length=60,minimum_frequency=60,maximum_frequency=2500)
    ev=sorted((float(a),float(b),int(p),float(v)) for a,b,p,v,_ in ev)
    pickle.dump(dict(ev=ev,onset=out['onset'].astype('f2'),note=out['note'].astype('f2')),open(f'np_{f}.pkl','wb'))
    d=[b-a for a,b,_,_ in ev]; print(f,len(ev),'dur med %.2f'%np.median(d),'pitch',np.percentile([e[2] for e in ev],[5,50,95]))
