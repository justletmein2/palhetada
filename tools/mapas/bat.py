from mapas import *
def bateria(nome, G, g_por_batida=None):
    """separa os ataques da faixa de bateria em peças e limpa pelo padrão que se repete"""
    x, sr = sf.read(W(nome)); x = x.mean(1); F = Faixa(nome)
    hop = 220; N = 2048; w = np.hanning(N); n = (len(x) - N) // hop
    S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, N)[::hop][:n] * w, axis=1)).astype('f4'); fr = np.fft.rfftfreq(N, 1 / sr)
    B = {k: 20 * np.log10(S[:, (fr >= a) & (fr < b)].mean(1) + 1e-5) for k, (a, b) in dict(sub=(35, 110), med=(150, 400), cor=(1500, 5000), agu=(7000, 14000)).items()}
    fps = sr / hop; ev = []
    for i in picos(F.on, .3):
        t = F.ataque(i / 100); c = int((t - N / 2 / sr) * fps)
        if c < 6 or c + 45 >= n or F.nivel(t, .06) < F.alto - 32: continue
        sobe = {k: float(v[c + 3:c + 8].max() - v[max(0, c - 6):c + 1].mean()) for k, v in B.items()}; niv = {k: float(v[c + 3:c + 8].max()) for k, v in B.items()}
        cauda = float(B['agu'][c + 30:c + 42].mean() - B['agu'][c + 3:c + 8].max())
        ev.append(dict(t=t, f=float(F.on[i]), sobe=sobe, niv=niv, cauda=cauda))
    T = np.array([e['t'] for e in ev]); V = {k: np.array([e['niv'][k] for e in ev]) for k in B}
    for e in ev:
        viz = np.abs(T - e['t']) < 12; P = {k: np.percentile(V[k][viz], 80) for k in B}      # compara com o volume daquele trecho
        r = {k: e['niv'][k] - P[k] for k in B}; s = e['sobe']; pc = set()
        if r['sub'] > -7 and s['sub'] > 5: pc.add('bumbo')
        if r['cor'] > -8 and s['cor'] > 7 and r['med'] > -10 and s['med'] > 4: pc.add('caixa')
        if r['agu'] > -4 and s['agu'] > 9 and e['cauda'] > -9: pc.add('prato')
        if not pc and s['med'] > 6 and r['med'] > -6 and r['cor'] < -10: pc.add('tom')
        if not pc and max(r.values()) > -14:
            k = max(r, key=lambda k: r[k] + min(s[k], 12) * .4); pc.add({'sub': 'bumbo', 'med': 'caixa', 'cor': 'caixa', 'agu': 'chimbal'}[k])
        e['pc'] = pc
    return F, ev
PRI = {'prato': 0, 'caixa': 1, 'bumbo': 2, 'tom': 3, 'chimbal': 4}
def mapas_bateria(ev, G, tercina=None):
    """limpa pelo padrão que se repete e distribui pelas dificuldades. Fácil = só bumbo e caixa, um por vez."""
    L = []
    for e in ev:
        g = G.perto(e['t'] - G.desvio); alvo = G.t[g] + G.desvio; b = int(G.idx[g]); q = round(float(G.pos[b] - 1 + G.idx[g] - b), 2)
        for p in e['pc']: L.append(dict(t=e['t'], tt=alvo if abs(alvo - e['t']) < .04 else e['t'], q=q, c=int(G.comp[b]), peca=p, f=e['f'], peso=float(G.peso[g])))
    for n in L:      # quantos compassos vizinhos têm essa mesma batida
        n['rep'] = len({m['c'] for m in L if m['peca'] == n['peca'] and m['q'] == n['q'] and abs(m['c'] - n['c']) <= 4}) / 9
    out = {}
    for dif, pecas, gap, juntos, minrep in [('facil', ('bumbo', 'caixa'), .55, 1, .3), ('medio', ('bumbo', 'caixa', 'prato'), .36, 1, .22), ('dificil', ('bumbo', 'caixa', 'prato', 'tom', 'chimbal'), .24, 2, .22)]:
        C = [n for n in L if n['peca'] in pecas and (n['rep'] >= minrep or (n['f'] > .8 and n['peso'] >= 2) or n['peca'] in ('prato', 'tom'))]
        if dif != 'dificil': C = [n for n in C if n['peso'] >= (2 if dif == 'facil' else 1)]
        C = [n for n in C if not (n['peca'] == 'chimbal' and n['peso'] < 2) and not (n['peca'] == 'prato' and n['peso'] < 2)]
        imp = lambda n: n['peso'] + 1.6 * n['rep'] + n['f'] + {'prato': 1.2, 'caixa': .9, 'bumbo': .6, 'tom': .2, 'chimbal': -1.2}[n['peca']]
        pegos = []; ultPrato = -9
        for n in sorted(C, key=lambda n: -imp(n)):
            v = [m for m in pegos if abs(m['tt'] - n['tt']) < gap - .012]
            mesmo = [m for m in v if abs(m['tt'] - n['tt']) < .02]
            if len(mesmo) != len(v) or len(mesmo) >= juntos: continue
            if n['peca'] == 'prato' and any(m['peca'] == 'prato' and abs(m['tt'] - n['tt']) < 1.5 for m in pegos): continue
            pegos.append(n)
        pegos.sort(key=lambda n: (n['tt'], PRI[n['peca']])); alt = 0; r = []
        for n in pegos:
            p = n['peca']
            if p == 'tom': p = ('tom1', 'tom2')[alt % 2]; alt += 1
            tq = round(float(n['tt']), 3)
            if r and tq - r[-1]['t'] < .02: tq = r[-1]['t']
            r.append(dict(t=tq, trilha={'bumbo': 0, 'caixa': 1, 'tom1': 1, 'chimbal': 2, 'tom2': 2, 'prato': 3}[p], peca=p, dur=0.))
        out[dif] = r
    return out

def mapas_sabre(ev, G):
    """notas voadoras: bumbo = vermelha (esquerda), caixa = azul (direita), prato = as duas juntas"""
    P = {}
    for e in ev:
        g = G.perto(e['t'] - G.desvio)
        if G.peso[g] >= 1: P.setdefault(g, set()).update(e['pc'])
    out = {}
    for dif, minpeso, gap, gm in [('facil', 2, .75, 1.2), ('medio', 2, .38, .7), ('dificil', 1, .26, .45)]:
        r = []; ult = [-9, -9]; ut = -9; mao = 0
        for g in sorted(P):
            t = float(G.t[g] + G.desvio); pc = P[g]
            if G.peso[g] < minpeso or t - ut < gap or not pc: continue
            if 'prato' in pc and dif != 'facil' and min(t - ult[0], t - ult[1]) >= gm * .8: ms = [0, 1]
            else:
                m = 1 if 'caixa' in pc and 'bumbo' not in pc else 0 if 'bumbo' in pc and 'caixa' not in pc else mao
                if t - ult[m] < gm: m = 1 - m
                if t - ult[m] < gm * .7: continue
                ms = [m]
            k = int(G.idx[g]) % 4
            for m in ms:
                fora = len(ms) == 2 or (int(G.idx[g]) // 4) % 2 == 0
                r.append(dict(t=round(t, 3), lado=m, col=(0 if fora else 1) if m == 0 else (3 if fora else 2), row=2 if len(ms) == 2 else [1, 0, 2, 1][k])); ult[m] = t
            ut = t; mao = 1 - ms[-1]
        out[dif] = r
    return out

if __name__ == '__main__':
    from collections import Counter
    for s, f, comp, sub in [('blues', 'blues_bateria', 6, 2), ('chiko', 'chiko_bateria', 4, 4), ('dracula', 'dracula_bateria', 4, 4), ('forro', 'forro_bateria', 4, 4), ('pipoca', 'pipoca_sp_drums', 4, 4), ('jeff', 'jeff_sp_drums', 4, 4)]:
        t, pos, ch = tempo(s); F, ev = bateria(f, None); G = Grade(t, pos, sub, comp, np.array([e['t'] for e in ev]))
        H = {p: Counter() for p in ['bumbo', 'caixa', 'prato', 'chimbal', 'tom']}; nb = G.comp.max()
        for e in ev:
            g = G.perto(e['t']); k = G.idx[g]; b = int(k); q = (G.pos[b] - 1 + k - b)
            for p in e['pc']: H[p][round(float(q), 2)] += 1
        print(s, len(ev), 'compassos', nb, 'tercina %.0f%%' % (100 * np.mean(G.subs == 3)))
        for p, c in H.items(): print('   ', p, ' '.join(f'{k}:{v}' for k, v in sorted(c.items())))
