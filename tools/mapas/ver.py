import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mapas import *
def ver(s, F, G, ch, N, a, z, out):
    fig, ax = plt.subplots(4, 1, figsize=(20, 11), sharex=True, gridspec_kw=dict(height_ratios=[3, 1, 1, 1]))
    for x in F.ev:
        if x[1] > a and x[0] < z: ax[0].plot([x[0], x[1]], [x[2]] * 2, color=plt.cm.magma_r(.2 + .8 * min(1, x[3])), lw=4)
    for c in ch:
        if a <= c[0] <= z: ax[0].axvline(c[0], color='g', lw=1); ax[0].text(c[0], ax[0].get_ylim()[1], c[2], color='g')
    for k, d in enumerate(['dificil', 'medio', 'facil']):
        for n in N[d]:
            if a <= n['t'] <= z: ax[k + 1].plot([n['t'], n['t'] + max(.03, n['dur'])], [n['trilha']] * 2, color=['#2a2', '#d22', '#cb0', '#28d'][n['trilha']], lw=9, solid_capstyle='butt')
        ax[k + 1].set_ylim(-.6, 3.6); ax[k + 1].set_ylabel(d)
    for b, p in zip(G.bat, G.pos):
        if a <= b <= z:
            for x in ax: x.axvline(b, color='k', lw=1.4 if p == 1 else .3, alpha=.5)
    ax[0].set_xlim(a, z); plt.tight_layout(); plt.savefig(out, dpi=55); plt.close()
