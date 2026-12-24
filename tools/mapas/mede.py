import json,numpy as np,os,sys
from mapas import picos
P='/home/claude/palhetada/public/faixas'
on={'blues':dict(guitarra='blues_guitarra',teclado='blues_tec',bateria='blues_bateria'),'chiko':dict(guitarra='chiko_guitarra',teclado='chiko_tec',bateria='chiko_bateria'),'dracula':dict(guitarra='dracula_guitarra',teclado='dracula_tec',bateria='dracula_bateria'),'forro':dict(guitarra='forro_sp_other',bateria='forro_bateria'),'pipoca':dict(guitarra='pipoca_sp_other',bateria='pipoca_sp_drums'),'jeff':dict(guitarra='jeff_sp_other',bateria='jeff_sp_drums')}
for s in on:
  for nome,raiz in [('ANTIGO',P),('NOVO','out')]:
    m=json.load(open(f'{raiz}/{s}/mapa.json')); L=[]
    for d in ('dificil','medio','facil'):
      for i,f in on[s].items():
        n=m['notas'][d].get(i)
        if not n: continue
        a=np.array(picos(np.load(f'on_{f}.npy'),.2))/100; t=np.array(sorted({x['t'] for x in n}))
        e=np.abs(t[:,None]-a[None]).min(1); g=np.diff(t)
        L.append(f"{d[:3]}/{i[:4]} n={len(t)} {100*(e<.05).mean():.0f}% ruim>{100*(e>.08).mean():.0f}% gap{g.min():.2f} pico{max(((t>=x)&(t<x+2)).sum() for x in t)/2:.1f}/s")
    print(s,nome,' | '.join(L))
