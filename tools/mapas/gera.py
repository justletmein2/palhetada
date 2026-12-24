"""gera out/<pasta>/mapa.json (e, com --audio, os mp3 das faixas). Uso: python gera.py [--audio] [pasta...]"""
import subprocess, sys, warnings; warnings.filterwarnings('ignore')
from mapas import *
from bat import bateria, mapas_bateria, mapas_sabre
S = {
 'blues':   dict(previa=111,guit='blues_guitarra', tec='blues_tec', bat='blues_bateria', comp=6, sub=2, nomes={'teclado': ['Piano', '🎹']},
                 partes=[(0,'guitarra'),(23,'teclado'),(45,'guitarra'),(67.1,'bateria'),(81.8,'guitarra'),(89.2,'sabre'),(104,'guitarra'),(126.1,'bateria'),(140.9,'teclado'),(155.7,'sabre'),(170.5,'guitarra')], op=dict(gapD=.13)),
 'chiko':   dict(previa=166,guit='chiko_guitarra', tec='chiko_tec', bat='chiko_bateria', comp=4, sub=4, terc=True, nomes={'teclado': ['Sintetizador', '🎛️']},
                 partes=[(0,'guitarra'),(49.7,'bateria'),(63.1,'teclado'),(76.5,'guitarra'),(123.3,'bateria'),(136.7,'teclado'),(143.4,'guitarra'),(187,'sabre'),(228,'bateria'),(242.6,'teclado'),(249.1,'guitarra')], op=dict(gapD=.135, gapM=.26, minM=2.6, minF=4, pctAcorde=75)),
 'dracula': dict(previa=62,guit='dracula_guitarra', tec='dracula_tec', bat='dracula_bateria', comp=4, sub=4, nomes={'teclado': ['Órgão', '🎹']},
                 partes=[(0,'guitarra'),(13.9,'teclado'),(20.8,'bateria'),(41.3,'guitarra'),(109.3,'teclado'),(129.8,'guitarra'),(136.1,'sabre'),(149.7,'teclado'),(163.3,'guitarra')], op=dict()),
 'forro':   dict(previa=74,guit='forro_sp_other', bat='forro_bateria', comp=4, sub=4, nomes={'guitarra': ['Sanfona', '🪗'], 'bateria': ['Zabumba', '🥁']}, teclas=True,
                 partes=[(0,'guitarra'),(33.7,'bateria'),(47.1,'guitarra'),(74,'sabre'),(87.4,'guitarra'),(107.6,'bateria'),(121.1,'guitarra')], op=dict(gapD=.1, gapM=.2, minM=2.2, minF=3.9, legato=False, pctAcorde=82)),
 'pipoca':  dict(previa=77,guit='pipoca_sp_other', bat='pipoca_sp_drums', comp=4, sub=4, nomes={},
                 partes=[(0,'guitarra'),(62.2,'bateria'),(77.2,'sabre'),(92.2,'guitarra'),(159,'bateria'),(173.8,'sabre'),(188.6,'guitarra')], op=dict(piso=20)),
 'jeff':    dict(previa=74,guit='jeff_sp_other', bat='jeff_sp_drums', comp=4, sub=4, nomes={},
                 partes=[(0,'guitarra'),(59.7,'bateria'),(74.5,'guitarra'),(104.1,'sabre'),(118.9,'bateria'),(133.7,'guitarra'),(192.6,'bateria'),(207.3,'sabre'),(222,'guitarra')], op=dict(gapD=.125, gapM=.23, minM=2.3)),
}
def analisa(s):
    c = S[s]; t, pos, ch = tempo(s); Fg = Faixa(c['guit']); at = np.array(picos(Fg.on, .35)) / 100 if c.get('terc') else None
    G = Grade(t, pos, c['sub'], c['comp'], at); N, ev = melodia(Fg, G, ch, c['op']); r = dict(c=c, G=G, Fg=Fg, ch=ch, guitarra=N, ev=ev)
    if c.get('tec'): r['Ft'] = Faixa(c['tec']); G2 = Grade(t, pos, c['sub'], c['comp'], at); r['teclado'], r['evt'] = melodia(r['Ft'], G2, ch, dict(c['op'], gapD=.16, gapM=.27, piso=18, legato=False))
    Fb, eb = bateria(c['bat'], None); d = [e['t'] - G.t[G.perto(e['t'])] for e in eb]; G.desvio = float(np.median([x for x in d if abs(x) < .04])); r['eb'] = eb
    r['bateria'], r['sabre'] = mapas_bateria(eb, G), mapas_sabre(eb, G); return r
def audio(s, r):
    c = r['c']; ld = lambda f: sf.read(W(f))[0]; orig = f'wav/{s}_orig.wav'
    mix = ld(s + '_orig') if os.path.exists(os.path.join(AQUI, orig)) else ld(s + '_mix'); X = {'guitarra': ld(c['guit']), 'bateria': ld(c['bat'])}
    if c.get('tec'): X['teclado'] = ld(c['tec'])
    n = min([len(mix)] + [len(x) for x in X.values()]); fundo = mix[:n].copy(); o = os.path.join(AQUI, 'out', s)
    for k in X: X[k] = X[k][:n].mean(1); fundo -= X[k][:, None]       # instrumentos em mono (metade da memória no celular); a soma continua igual
    X = {'fundo': fundo, **X}
    for k, x in X.items():
        sf.write('/tmp/f.wav', np.clip(x, -1, 1), 44100); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/f.wav', '-b:a', '144k' if k == 'fundo' else '80k', f'{o}/{k}.mp3'], check=True)
    sf.write('/tmp/p.wav', mix[int(c.get('previa', 60) * 44100):][:44100 * 14], 44100)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/p.wav', '-af', 'afade=t=in:d=0.4,afade=t=out:st=12.5:d=1.5', '-b:a', '96k', f'{o}/previa.mp3'], check=True)
    return n
if __name__ == '__main__':
    alvo = [a for a in sys.argv[1:] if not a.startswith('-')] or list(S)
    for s in alvo:
        r = analisa(s); c, G = r['c'], r['G']; o = os.path.join(AQUI, 'out', s); os.makedirs(o, exist_ok=True)
        db = G.bat[G.pos == 1]; ini = lambda t: 0. if t == 0 else round(float(db[np.abs(db - t).argmin()]) - .03, 3)
        notas = {d: {k: r[k][d] for k in ('guitarra', 'teclado', 'bateria', 'sabre') if k in r} for d in ('facil', 'medio', 'dificil')}
        m = dict(v=2, id=s, faixas=['fundo', 'guitarra', 'bateria'] + (['teclado'] if 'teclado' in r else []), duracao=round(r['Fg'].dur, 2), amostras=int(round(r['Fg'].dur * 44100)),
                 batidas=[round(float(x), 3) for x in G.bat], fortes=[int(i) for i in np.where(G.pos == 1)[0]], nomes=c['nomes'], teclas=bool(c.get('teclas')), partes=[dict(t=ini(t), instr=i) for t, i in c['partes']], notas=notas)
        vel = os.path.join(o, 'mapa.json')
        if os.path.exists(vel): m['amostras'] = json.load(open(vel))['amostras']; m['duracao'] = round(m['amostras'] / 44100, 2)
        if '--audio' in sys.argv: m['amostras'] = audio(s, r); m['duracao'] = round(m['amostras'] / 44100, 2)
        json.dump(m, open(f'{o}/mapa.json', 'w'), separators=(',', ':'), ensure_ascii=False)
        print(s, ' | '.join(d + ' ' + ' '.join(f'{k[:4]} {len(set(n["t"] for n in v)) / m["duracao"]:.1f}/s' + (f'(ac {len(v) - len(set(n["t"] for n in v))} lg {sum(1 for n in v if n.get("dur", 0) > 0)})' if k in ('guitarra', 'teclado') else '') for k, v in notas[d].items()) for d in notas))
