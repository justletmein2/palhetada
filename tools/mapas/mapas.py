"""Mapas do Palhetada a partir das faixas separadas.
Etapas (rode com o Python 3.10 do README em tools/): tempo.py (batidas+acordes, madmom), ataques.py (ataques, madmom),
notas.py (transcrição nota a nota, basic-pitch) e este arquivo (escolhe as notas, as trilhas e as dificuldades)."""
import json, pickle, sys, os
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d, maximum_filter1d

AQUI = os.path.dirname(os.path.abspath(__file__))
W = lambda f: os.path.join(AQUI, 'wav', f + '.wav')

# ---------- tempo ----------
def tempo(s):
    d = json.load(open(os.path.join(AQUI, f'tempo_{s}.json')))
    b = np.array(d['batidas']); t, pos = b[:, 0].copy(), b[:, 1].astype(int)
    # alisa (o detector só enxerga de 10 em 10 ms): reta local em volta de cada batida
    n = len(t); s2 = t.copy()
    for i in range(n):
        a, z = max(0, i - 8), min(n, i + 9); x = np.arange(a, z)
        dif = np.diff(t[a:z])
        if np.ptp(dif) > 0.06: continue      # tempo mudou por aqui: não alisa
        k = np.polyfit(x, t[a:z], 1); s2[i] = np.polyval(k, i)
    return s2, pos, d['acordes']

class Grade:
    """batidas + subdivisões; 'peso' métrico de cada ponto (tempo forte vale mais)"""
    def __init__(g, t, pos, sub, compasso, ataques=None):
        P, peso, idx = [], [], []
        g.subs = np.full(len(t), sub)
        if ataques is not None and sub == 4:      # trechos em tercina (3 por batida) em vez de 4
            for i in range(0, len(t) - 1, 4):
                a, z = max(0, i - 4), min(len(t) - 1, i + 8); q = ataques[(ataques >= t[a]) & (ataques < t[z])]
                if len(q) < 8: g.subs[i:i + 4] = g.subs[i - 1] if i else sub; continue
                f = np.interp(q, t[a:z + 1], np.arange(z - a + 1)); r = lambda n: np.mean(np.abs(f * n - np.round(f * n))) / .25
                g.subs[i:i + 4] = 3 if r(3) < r(4) - .12 else 4
        for i in range(len(t) - 1):
            sub = int(g.subs[i])
            for k in range(sub):
                P.append(t[i] + (t[i + 1] - t[i]) * k / sub)
                if k == 0:
                    p = pos[i]
                    w = 4 if p == 1 else 3 if (compasso == 4 and p == 3) or (compasso == 6 and p == 4) else 2
                    if compasso == 6 and p not in (1, 4): w = 1.2
                elif k * 2 == sub: w = 1 if compasso != 6 else 0.4
                else: w = 0.3
                peso.append(w); idx.append(i + k / sub)
        g.t, g.peso, g.idx, g.sub, g.pos, g.bat = np.array(P), np.array(peso), np.array(idx), 12, pos, t
        g.comp = np.cumsum(pos == 1)          # nº do compasso de cada batida
    def perto(g, x):
        i = np.searchsorted(g.t, x); i = np.clip(i, 1, len(g.t) - 1)
        return i if g.t[i] - x < x - g.t[i - 1] else i - 1

# ---------- som ----------
class Faixa:
    def __init__(f, nome):
        x, sr = sf.read(W(nome)); x = x.mean(1) if x.ndim > 1 else x
        f.sr, f.hop = sr, sr // 500          # nível a cada 2 ms
        n = len(x) // f.hop
        f.db = 10 * np.log10(uniform_filter1d((x[:n * f.hop].reshape(n, -1) ** 2).mean(1), 5) + 1e-9)
        hp = np.diff(x, prepend=0.)          # realça agudos: o "tchic" do ataque
        f.dbh = 10 * np.log10(uniform_filter1d((hp[:n * f.hop].reshape(n, -1) ** 2).mean(1), 3) + 1e-10)
        f.x, f.dur = x, len(x) / sr
        f.alto = np.percentile(f.db, 92)
        a = os.path.join(AQUI, f'on_{nome}.npy'); f.on = np.load(a) if os.path.exists(a) else None
        p = os.path.join(AQUI, f'np_{nome}.pkl'); d = pickle.load(open(p, 'rb')) if os.path.exists(p) else None
        f.ev = d['ev'] if d else []; f.note = d['note'].astype('f4') if d else None
        f.evt = np.array([e[0] for e in f.ev]) if d else None
    def nivel(f, t, d=0.1):
        a = max(0, int(t * 500)); v = f.db[a:a + max(1, int(d * 500))]
        return float(10 * np.log10((10 ** (v / 10)).mean())) if len(v) else -90.
    def ataque(f, t):
        """instante exato: onde a energia sobe mais rápido, perto do que o detector achou"""
        a, z = max(6, int((t - .045) * 500)), min(len(f.dbh) - 6, int((t + .035) * 500))
        if z - a < 4: return t
        i = np.arange(a, z); sub = f.dbh[i + 4] - f.dbh[i - 4]
        k = int(np.argmax(sub)); return (i[k] - 1) / 500 if sub[k] > 2.5 else t

def picos(on, limiar):
    m = maximum_filter1d(on, 5); return [i for i in range(2, len(on) - 2) if on[i] >= limiar and on[i] == m[i]]

# ---------- notas de um instrumento afinado ----------
def eventos(F, G, limiar=.35, legato=True, piso=22):
    ev = []
    for i in picos(F.on, limiar):
        t = i / 100
        if F.nivel(t + .01, .08) < F.alto - piso: continue
        ev.append(dict(t=F.ataque(t), f=float(F.on[i]), leg=False))
    if legato:   # nota nova sem palhetada (ligado): só quando a transcrição tem certeza
        ts = np.array([e['t'] for e in ev]) if ev else np.array([0.])
        for a, b, p, v in F.ev:
            if v < .55 or b - a < .12 or np.abs(ts - a).min() < .09 or F.nivel(a, .08) < F.alto - piso + 6: continue
            jun = [e for e in F.ev if abs(e[0] - a) < .04]
            if len(jun) > 2: continue
            ev.append(dict(t=a, f=.3 + v / 4, leg=True)); ts = np.append(ts, a)
    ev.sort(key=lambda e: e['t'])
    out = []
    for e in ev:
        if out and e['t'] - out[-1]['t'] < .06:
            if e['f'] > out[-1]['f']: out[-1] = e
            continue
        out.append(e)
    # desvio constante entre a grade e o som
    d = np.array([e['t'] - G.t[G.perto(e['t'])] for e in out]); passo = np.median(np.diff(G.t))
    G.desvio = float(np.median(d[np.abs(d) < passo * .35])) if len(d) else 0.
    for k, e in enumerate(out):
        prox = out[k + 1]['t'] if k + 1 < len(out) else F.dur
        t = e['t']; j = [x for x in F.ev if -.05 <= x[0] - t <= .07 and x[3] >= .28]
        if not j: j = [x for x in F.ev if x[0] < t and x[1] > t + .05 and x[3] >= .4]
        e['notas'] = sorted({x[2]: x[3] for x in j}.items())
        if e['notas']:
            mx = max(v for _, v in e['notas']); ps = dict(e['notas'])
            # sem os harmônicos (oitava/quinta de cima mais fracas que a nota de baixo)
            lim = [(p, v) for p, v in e['notas'] if v >= .55 * mx and not any(ps.get(p - h, 0) > v * 1.15 for h in (12, 19, 24))]
            e['cand'] = [(p, v / mx) for p, v in (lim or e['notas'])]; e['p'] = max(lim or e['notas'])[0]; e['baixo'] = min(p for p, v in e['notas'] if v >= .45 * mx)
            e['vozes'] = len({p % 12 for p, v in e['notas'] if v >= .5 * mx})
        else:
            a = int(t * 86.13); q = F.note[a + 1:a + 9].mean(0) if F.note is not None and a + 9 < len(F.note) else None
            e['p'] = e['baixo'] = int(np.argmax(q)) + 21 if q is not None and q.max() > .15 else None; e['vozes'] = 1
        # quanto tempo o som continua (até cair 9 dB ou a próxima nota)
        n0 = F.nivel(t + .02, .06); z = t + .1
        while z < prox - .02 and F.nivel(z, .04) > max(n0 - 9, F.alto - piso - 3): z += .04
        e['fim'] = min(z, prox)
        g = G.perto(t - G.desvio); e['g'] = g; e['peso'] = float(G.peso[g]); alvo = G.t[g] + G.desvio
        e['tt'] = alvo if abs(alvo - t) < .032 else t       # encaixa no tempo quando o músico também encaixou
        e['naGrade'] = abs(alvo - t) < .032
    # a melodia é UMA linha: entre os sons do momento, segue o mais forte que dá continuidade à nota anterior
    seq = [e for e in out if e.get('cand')]
    if seq:
        custo = [np.array([1.6 * (1 - v) - .015 * p for p, v in seq[0]['cand']])]; volta = [None]
        for a, b in zip(seq[:-1], seq[1:]):
            solto = b['t'] - a['t'] > 1.2
            M = np.array([[custo[-1][i] + (0 if solto else .085 * min(14, abs(q - p))) for i, (q, _) in enumerate(a['cand'])] for p, _ in b['cand']])
            volta.append(M.argmin(1)); custo.append(M.min(1) + np.array([1.6 * (1 - v) - .015 * p for p, v in b['cand']]))
        k = int(custo[-1].argmin())
        for e, v in zip(seq[::-1], volta[::-1]):
            e['p'] = e['cand'][k][0]; k = int(v[k]) if v is not None else 0
    return out

def escolher(ev, gap, pesoMetro, minimo=0):
    """fica com as notas mais importantes, respeitando o espaço mínimo entre elas"""
    imp = np.array([e['imp'] + pesoMetro * e['peso'] for e in ev]); t = np.array([e['tt'] for e in ev]); vivo = np.zeros(len(ev), bool)
    for k in np.argsort(-imp):
        if imp[k] < minimo: break
        a, z = np.searchsorted(t, t[k] - gap + .012), np.searchsorted(t, t[k] + gap - .012)
        if not vivo[a:z].any(): vivo[k] = True
    return [e for e, v in zip(ev, vivo) if v]

def importancia(ev, acordes):
    muda = np.array([a[0] for a in acordes if a[2] != 'N'])
    fm = np.array([e['f'] for e in ev]); ref = np.percentile(fm, 90) if len(fm) else 1
    for k, e in enumerate(ev):
        e['muda'] = bool(len(muda) and np.abs(muda - e['t']).min() < .14)
        i = 1.6 * min(1.2, e['f'] / ref) + 1.2 * min(1, (e['fim'] - e['t']) / .5) + (1.6 if e['muda'] else 0) - (1. if e['leg'] else 0)
        if k and e['p'] is not None and ev[k - 1]['p'] is not None and e['p'] != ev[k - 1]['p']: i += .5
        e['imp'] = i

# ---------- trilhas: o desenho das notas segue o desenho da melodia ----------
def trilhas(ev, G):
    """caminho de menor custo: subiu o som = vai pra direita, desceu = esquerda, mesma nota = mesma trilha"""
    n = len(ev)
    if not n: return []
    p = [e['p'] for e in ev]
    for i in range(n):
        if p[i] is None: p[i] = p[i - 1] if i and p[i - 1] is not None else next((x for x in p[i:] if x is not None), 60)
    t = np.array([e['tt'] for e in ev]); p = np.array(p, float); alvo = np.zeros(n)
    for i in range(n):
        v = np.unique(p[(t > t[i] - 3.2) & (t < t[i] + 3.2)])
        alvo[i] = 1.5 if len(v) == 1 else 3 * np.searchsorted(v, p[i]) / (len(v) - 1)
    C = np.zeros((n, 4)); V = np.zeros((n, 4), int); C[0] = np.abs(np.arange(4) - alvo[0])
    for i in range(1, n):
        d = p[i] - p[i - 1]; solto = t[i] - t[i - 1] > 1.3
        for b in range(4):
            c = np.empty(4)
            for a in range(4):
                m = b - a
                if solto: x = 0
                elif abs(d) < .5: x = 0 if m == 0 else 4
                elif d * m > 0: x = .5 * (abs(m) - (1 if abs(d) <= 4 else 2)) ** 2 * .5
                elif m == 0: x = 2.6
                else: x = 2.2 if abs(m) >= 2 else 3   # sem espaço pra subir: "dá a volta"
                c[a] = C[i - 1, a] + x
            V[i, b] = int(np.argmin(c)); C[i, b] = c.min() + .55 * abs(b - alvo[i])
    r = [int(np.argmin(C[-1]))]
    for i in range(n - 1, 0, -1): r.append(int(V[i, r[-1]]))
    r = r[::-1]
    # compasso igual a um anterior (mesmo ritmo e mesmas notas) repete o mesmo desenho
    comp = {}
    for i, e in enumerate(ev): comp.setdefault(int(G.comp[int(G.idx[e['g']])]), []).append(i)
    vistos = {}
    for k, ii in comp.items():
        if len(ii) < 3: continue
        ini = min(np.where(G.comp == k)[0]); ass = tuple((round((G.idx[ev[i]['g']] - ini) * G.sub), int(p[i])) for i in ii)
        if ass in vistos: 
            for i, x in zip(ii, vistos[ass]): r[i] = x
        else: vistos[ass] = [r[i] for i in ii]
    return r

FORMAS = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]
def montar(ev, G, acordes, dif, op):
    """notas prontas: trilha, nota longa e acorde (2 dedos)"""
    longa = {'facil': .62, 'medio': .5, 'dificil': .42}[dif]; tr = trilhas(ev, G); out = []; antF = None; antC = None
    no = lambda x: next((a[2] for a in acordes if a[0] <= x + .06 < a[1]), 'N')
    lim = np.percentile([e['f'] for e in ev], op.get('pctAcorde', 60)) if ev else 0
    for i, (e, l) in enumerate(zip(ev, tr)):
        prox = ev[i + 1]['tt'] if i + 1 < len(ev) else e['fim'] + 9; vago = prox - e['tt']; ant = e['tt'] - ev[i - 1]['tt'] if i else 9
        dur = min(e['fim'], prox - .1) - e['tt'] if dif != 'dificil' else min(e['fim'], prox - .07) - e['tt']
        dur = round(float(dur), 3) if dur >= longa else 0.
        c = no(e['t']); forte = e['vozes'] >= 2 and e['f'] >= lim and vago >= .24 and ant >= .2
        dois = dif != 'facil' and forte and (e['muda'] or e['peso'] >= (3 if dif == 'medio' else 2) or dur > 0) and not e['leg']
        if op.get('semAcorde'): dois = dois and e['muda']
        t = round(float(e['tt']), 3)
        if dois:
            if c == antC and antF is not None and c != 'N': f = antF
            else:
                f = min(FORMAS, key=lambda q: abs((q[0] + q[1]) / 2 - l) + (3 if q == antF else 0) + (.3 if q[1] - q[0] == 2 else 0))
            antF, antC = f, c
            for k in f: out.append(dict(t=t, trilha=k, dur=dur))
        else: out.append(dict(t=t, trilha=l, dur=dur))
    return out

def melodia(F, G, acordes, op):
    ev = eventos(F, G, op.get('limiar', .35), op.get('legato', True), op.get('piso', 22)); importancia(ev, acordes)
    q = {}
    base = escolher(ev, op.get('gapD', .115), .35)
    q['dificil'] = base
    for e in base: pass
    q['medio'] = escolher(base, op.get('gapM', .21), .9, op.get('minM', 1.9))
    q['facil'] = escolher(q['medio'], op.get('gapF', .42), 1.3, op.get('minF', 3.4))
    return {d: montar([dict(e) for e in v], G, acordes, d, op) for d, v in q.items()}, ev
