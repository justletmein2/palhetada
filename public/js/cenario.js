// Cenários do Palhetada: um pra cada música, tudo desenhado por código.
// Cada cenário tem uma parte parada (vira uma imagem só, leve no celular) e uma parte que mexe na batida.
// `p` = altura do chão do palco, onde o boneco dança.
const TAU = Math.PI * 2;
const sorte = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const ret = (g, x, y, w, h, r, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
const bola = (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };
function ceu(g, W, H, cores) { const l = g.createLinearGradient(0, 0, 0, H); cores.forEach(([k, c]) => l.addColorStop(k, c)); g.fillStyle = l; g.fillRect(0, 0, W, H); }
function brilho(g, x, y, r, rgb, a) { const l = g.createRadialGradient(x, y, 0, x, y, r); l.addColorStop(0, `rgba(${rgb},${a})`); l.addColorStop(1, `rgba(${rgb},0)`); g.fillStyle = l; g.fillRect(x - r, y - r, r * 2, r * 2); }
function chao(g, W, H, p, c1, c2, risco) {   // piso em perspectiva
  const l = g.createLinearGradient(0, p, 0, H); l.addColorStop(0, c1); l.addColorStop(1, c2); g.fillStyle = l; g.fillRect(0, p, W, H - p);
  g.strokeStyle = risco; g.lineWidth = 1.5;
  for (let i = -14; i <= 14; i++) { g.beginPath(); g.moveTo(W / 2 + i * W * 0.055, p); g.lineTo(W / 2 + i * W * 0.34, H); g.stroke(); }
}
function estrelas(g, W, h, n) { for (let i = 0; i < n; i++) { g.globalAlpha = 0.25 + sorte(i + 9) * 0.6; bola(g, sorte(i) * W, sorte(i + 50) * h, 0.6 + sorte(i + 99) * 1.1, '#fff'); } g.globalAlpha = 1; }

const CENAS = {
  // ---------- palco padrão (menu e músicas extras): show ao ar livre, à noite ----------
  palco: {
    fixo(g, W, H, p) {
      ceu(g, W, H, [[0, '#081428'], [0.3, '#12305a'], [1, '#0a1a33']]);
      estrelas(g, W, p, 40);
      brilho(g, W / 2, p, W * 0.75, '255,150,90', 0.4);
      for (const l of [-1, 1]) for (let k = 0; k < 3; k++) {   // caixas de som
        const s = Math.min(W * 0.2, p * 0.3), x = W / 2 + l * (W * 0.36 + (k === 2 ? 0 : 0)) - s / 2, y = p - s * (k + 1) * 0.94;
        if (y < p * 0.18) continue;
        ret(g, x, y, s, s * 0.9, 5, '#0b1526'); ret(g, x + 3, y + 3, s - 6, s * 0.9 - 6, 4, '#16253f');
        bola(g, x + s / 2, y + s * 0.45, s * 0.32, '#0a1322'); bola(g, x + s / 2, y + s * 0.45, s * 0.2, '#24395c'); bola(g, x + s / 2, y + s * 0.45, s * 0.07, '#0a1322');
      }
      chao(g, W, H, p, '#23406b', '#0a1629', 'rgba(255,255,255,.05)');
    },
    vivo(g, W, H, p, t, b, k) { holofotes(g, W, p, t, ['255,190,110', '120,200,255', '255,120,100'], 0.32 + k * 0.25); },
  },
  // ---------- Blues da Casquinha: barzinho azul, enfumaçado, com neon de sorvete ----------
  casquinha: {
    fixo(g, W, H, p) {
      ceu(g, W, H, [[0, '#071225'], [0.35, '#123a63'], [1, '#081427']]);
      const bw = 34, bh = 14;   // parede de tijolinho
      for (let y = 0, l = 0; y < p; y += bh, l++) for (let x = -(l % 2) * bw / 2; x < W; x += bw) { g.globalAlpha = 0.05 + sorte(x * 0.13 + l * 7) * 0.12; ret(g, x + 1, y + 1, bw - 2, bh - 2, 2, '#7fb4e6'); }
      g.globalAlpha = 1;
      const px = W * 0.04, pw = W * 0.27;   // prateleira de garrafas
      for (const [k, y] of [[0, p * 0.62], [1, p * 0.84]]) {
        for (let i = 0; i < 6; i++) { const h = p * (0.1 + sorte(i + k * 9) * 0.05), w = pw / 9, x = px + 4 + i * pw / 6.2, c = ['#2f8f6b', '#c8792f', '#3f7fc4', '#b5473c', '#d8b25a'][Math.floor(sorte(i * 3 + k) * 5)]; ret(g, x, y - h, w, h, 3, c); ret(g, x + w * 0.3, y - h * 1.35, w * 0.4, h * 0.45, 2, c); ret(g, x + 1.5, y - h * 0.9, 2, h * 0.7, 1, 'rgba(255,255,255,.35)'); }
        ret(g, px - 4, y, pw + 8, 5, 2, '#5b3a22');
      }
      brilho(g, W / 2, p * 0.7, W * 0.5, '255,196,120', 0.3);
      chao(g, W, H, p, '#4a3222', '#140d0a', 'rgba(0,0,0,.35)');
    },
    vivo(g, W, H, p, t, b, k) {
      // neon da casquinha (pisca de leve, como neon velho)
      const s = Math.min(W * 0.11, p * 0.2), x = W * 0.85, y = p * 0.6, on = Math.sin(t * 31) > 0.96 ? 0.35 : 0.8 + (1 - b.f) * 0.2;
      g.save(); g.globalAlpha = on; g.lineJoin = g.lineCap = 'round';
      brilho(g, x, y - s * 0.3, s * 2.4, '255,120,130', 0.35);
      for (const [lw, a] of [[7, 0.3], [2.6, 1]]) {
        g.lineWidth = lw; g.globalAlpha = on * a;
        g.strokeStyle = '#ffb45e'; g.beginPath(); g.moveTo(x - s * 0.5, y); g.lineTo(x, y + s * 1.2); g.lineTo(x + s * 0.5, y); g.closePath(); g.moveTo(x - s * 0.25, y); g.lineTo(x + s * 0.2, y + s * 0.7); g.moveTo(x + s * 0.25, y); g.lineTo(x - s * 0.2, y + s * 0.7); g.stroke();
        g.strokeStyle = '#ff7d8c'; g.beginPath(); g.arc(x, y - s * 0.08, s * 0.55, Math.PI, 0); g.stroke();
        g.strokeStyle = '#8fdcff'; g.beginPath(); g.arc(x, y - s * 0.62, s * 0.36, Math.PI * 0.95, Math.PI * 0.05); g.stroke();
      }
      g.restore();
      // luminárias balançando
      for (const fx of [0.27, 0.73]) { const a = Math.sin(t * 0.9 + fx * 9) * 0.06, lx = W * fx + Math.sin(a) * p * 0.24, ly = p * 0.24; g.strokeStyle = '#0a1222'; g.lineWidth = 2; g.beginPath(); g.moveTo(W * fx, 0); g.lineTo(lx, ly); g.stroke(); brilho(g, lx, ly + 6, W * 0.24, '255,205,130', 0.38 + k * 0.2); g.fillStyle = '#c0762f'; g.beginPath(); g.moveTo(lx - 15, ly + 6); g.lineTo(lx - 5, ly - 7); g.lineTo(lx + 5, ly - 7); g.lineTo(lx + 15, ly + 6); g.closePath(); g.fill(); bola(g, lx, ly + 7, 4, '#fff1c9'); }
      nevoa(g, W, p, t, '170,205,240', 0.1);
    },
  },
  // ---------- Chikorita na Garra: fliperama com máquinas de garra ----------
  chikorita: {
    fixo(g, W, H, p) {
      ceu(g, W, H, [[0, '#04161a'], [0.32, '#0c4142'], [1, '#04161a']]);
      g.strokeStyle = 'rgba(110,255,190,.13)'; g.lineWidth = 1.5;
      for (let i = -9; i <= 9; i++) { g.beginPath(); g.moveTo(W / 2 + i * W * 0.05, p * 0.42); g.lineTo(W / 2 + i * W * 0.22, 0); g.stroke(); }
      for (let i = 0; i < 6; i++) { const y = p * 0.42 * (1 - Math.pow(i / 6, 0.6)); g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
      for (const l of [0, 1]) maquina(g, W, p, l);
      brilho(g, W / 2, p * 0.8, W * 0.4, '120,255,180', 0.25);
      chao(g, W, H, p, '#0f4a48', '#041113', 'rgba(120,255,200,.09)');
    },
    vivo(g, W, H, p, t, b, k) {
      for (const l of [0, 1]) {   // a garra anda, desce e sobe
        const m = medMaq(W, p, l), c = (t * 0.22 + l * 0.5) % 1, x = m.x + m.w * (0.5 + 0.28 * Math.sin(c * TAU)), d = Math.max(0, Math.sin(c * TAU * 2 - 1)) * m.vh * 0.42, y = m.vy + 8 + d;
        g.strokeStyle = '#cfe9e4'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, m.vy + 2); g.lineTo(x, y); g.stroke();
        const ab = d > m.vh * 0.3 ? 3 : 7; g.lineWidth = 2.6; g.lineCap = 'round';
        g.beginPath(); g.moveTo(x, y); g.lineTo(x - ab, y + 7); g.lineTo(x - ab + 3, y + 13); g.moveTo(x, y); g.lineTo(x + ab, y + 7); g.lineTo(x + ab - 3, y + 13); g.stroke();
        for (let i = 0; i < 5; i++) { const on = (i + b.n) % 2 === 0; g.globalAlpha = on ? 1 : 0.3; bola(g, m.x + m.w * (0.14 + i * 0.18), m.y + m.w * 0.12, m.w * 0.045, ['#ffd23f', '#ff5a5a', '#6fe8ff'][i % 3]); } g.globalAlpha = 1;
      }
      const f = 0.25 + (1 - b.f) * (0.25 + k * 0.35);   // luz verde na batida
      brilho(g, W * 0.5, 0, W * 0.6, '70,240,160', f * 0.6);
    },
  },
  // ---------- Drácula, o Morceguinho: lua cheia, castelo e morcegos ----------
  dracula: {
    fixo(g, W, H, p) {
      ceu(g, W, H, [[0, '#070d1f'], [0.22, '#14284d'], [0.34, '#c25a35'], [1, '#0a1120']]);
      estrelas(g, W, p * 0.7, 50);
      const r = Math.min(W * 0.24, p * 0.36), lx = W * 0.5, ly = p * 0.55; brilho(g, lx, ly, r * 2.6, '255,226,170', 0.45); bola(g, lx, ly, r, '#ffedc4');
      for (const [a, c, q] of [[-0.4, -0.3, 0.17], [0.3, 0.2, 0.22], [0.1, -0.5, 0.1], [-0.2, 0.45, 0.12]]) bola(g, lx + a * r, ly + c * r, q * r, 'rgba(214,170,110,.35)');
      g.fillStyle = '#0d1830'; g.beginPath(); g.moveTo(0, p); g.lineTo(0, p * 0.8); g.quadraticCurveTo(W * 0.25, p * 0.62, W * 0.45, p * 0.9); g.quadraticCurveTo(W * 0.75, p * 0.66, W, p * 0.82); g.lineTo(W, p); g.fill();
      const cx = W * 0.14, u = Math.min(W * 0.05, p * 0.07);   // castelo
      for (const [dx, h] of [[-1.6, 4.6], [0, 6.6], [1.6, 5.2], [3, 3.6]]) { g.fillStyle = '#08101f'; g.fillRect(cx + dx * u, p * 0.86 - h * u, u * 1.4, h * u + p * 0.1); g.beginPath(); g.moveTo(cx + (dx - 0.2) * u, p * 0.86 - h * u); g.lineTo(cx + (dx + 0.7) * u, p * 0.86 - (h + 1.9) * u); g.lineTo(cx + (dx + 1.6) * u, p * 0.86 - h * u); g.fill(); ret(g, cx + (dx + 0.5) * u, p * 0.86 - (h - 0.8) * u, u * 0.4, u * 0.7, 3, '#ffb24d'); }
      const ax = W * 0.9;   // árvore seca
      g.strokeStyle = '#08101f'; g.lineCap = 'round'; const galho = (x, y, a, L, w) => { if (L < 5) return; const x2 = x + Math.cos(a) * L, y2 = y + Math.sin(a) * L; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke(); galho(x2, y2, a - 0.5, L * 0.68, w * 0.65); galho(x2, y2, a + 0.42, L * 0.62, w * 0.6); }; galho(ax, p, -Math.PI / 2 - 0.12, p * 0.2, 8);
      chao(g, W, H, p, '#1b2c4a', '#070c18', 'rgba(255,255,255,.035)');
      for (const [fx, s] of [[0.2, 0.05], [0.79, 0.06], [0.71, 0.04]]) { const q = W * s; brilho(g, W * fx, p, q * 2.4, '255,140,40', 0.4); g.fillStyle = '#e8741f'; for (const d of [-0.5, 0.5, 0]) { g.beginPath(); g.ellipse(W * fx + d * q, p - q * 0.5, q * 0.6, q * 0.62, 0, 0, TAU); g.fill(); } g.fillStyle = '#ffe58a'; for (const d of [-0.4, 0.4]) { g.beginPath(); g.moveTo(W * fx + d * q - q * 0.2, p - q * 0.5); g.lineTo(W * fx + d * q, p - q * 0.85); g.lineTo(W * fx + d * q + q * 0.2, p - q * 0.5); g.fill(); } g.fillRect(W * fx - q * 0.45, p - q * 0.33, q * 0.9, q * 0.13); }
    },
    vivo(g, W, H, p, t, b, k) {
      const n = 5 + Math.round(k * 6);
      for (let i = 0; i < n; i++) { const v = 0.04 + sorte(i) * 0.05, x = ((t * v + sorte(i + 20)) % 1.2 - 0.1) * W, y = p * (0.15 + sorte(i + 40) * 0.5) + Math.sin(t * 2 + i) * 10; morcego(g, i % 2 ? W - x : x, y, 9 + sorte(i + 60) * 11, Math.sin(t * 14 + i * 2)); }
      nevoa(g, W, p, t, '190,210,240', 0.13);
    },
  },
  // ---------- Forró Arretado: festa de São João ----------
  arretado: {
    fixo(g, W, H, p) {
      ceu(g, W, H, [[0, '#0c2147'], [0.2, '#24528c'], [0.33, '#f08a3c'], [1, '#3a1f14']]);
      estrelas(g, W, p * 0.5, 30);
      for (const [fx, w, c, tel] of [[0.0, 0.2, '#f2c14e', '#a63d2f'], [0.18, 0.14, '#4fa3c7', '#7a2f28'], [0.7, 0.15, '#e8694a', '#6b2b25'], [0.84, 0.2, '#6db36d', '#a63d2f']]) {   // casinhas coloridas
        const x = W * fx, l = W * w, h = Math.min(l * 0.95, p * 0.3); ret(g, x, p - h, l, h, 0, c); g.fillStyle = tel; g.beginPath(); g.moveTo(x - 6, p - h); g.lineTo(x + l / 2, p - h * 1.5); g.lineTo(x + l + 6, p - h); g.fill(); ret(g, x + l * 0.16, p - h * 0.62, l * 0.24, h * 0.62, 2, '#5a2f22'); ret(g, x + l * 0.58, p - h * 0.65, l * 0.24, h * 0.28, 2, '#ffe9a8');
      }
      brilho(g, W / 2, p, W * 0.55, '255,170,70', 0.45);
      chao(g, W, H, p, '#a9683a', '#2a140c', 'rgba(60,20,0,.16)');
    },
    vivo(g, W, H, p, t, b, k) {
      const cores = ['#ff5a48', '#ffd23f', '#3aa0ff', '#2fbf71', '#ffffff'];
      for (let l = 0; l < 3; l++) {   // varais de bandeirinha
        const y0 = p * (0.06 + l * 0.13), q = p * 0.11, n = Math.max(9, Math.round(W / 34)), v = x => y0 + q * 4 * x * (1 - x) + Math.sin(t * 1.6 + l + x * 6) * 2;
        g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 1; g.beginPath(); for (let i = 0; i <= n; i++) g.lineTo(i / n * W, v(i / n)); g.stroke();
        for (let i = 0; i < n; i++) { const x = (i + 0.5) / n, s = 8 + l, a = Math.sin(t * 3 + i + l) * 0.16; g.save(); g.translate(x * W, v(x)); g.rotate(a); g.fillStyle = cores[(i + l * 2) % 5]; g.beginPath(); g.moveTo(-s * 0.7, 0); g.lineTo(s * 0.7, 0); g.lineTo(s * 0.7, s * 1.9); g.lineTo(0, s * 1.25); g.lineTo(-s * 0.7, s * 1.9); g.closePath(); g.fill(); g.restore(); }
      }
      for (const fx of [0.13, 0.87]) {   // fogueiras
        const x = W * fx, s = Math.min(W * 0.06, p * 0.1) * (1 + (1 - b.f) * 0.12 + k * 0.25), y = p + s * 0.3; brilho(g, x, y - s, s * 4, '255,150,50', 0.4);
        for (const [r, c, d] of [[1, '#ff6a2a', 0], [0.68, '#ffab3a', 1], [0.36, '#fff0a6', 2]]) { const h = s * 2.5 * r * (0.86 + 0.14 * Math.sin(t * 11 + d * 2 + fx * 9)); g.fillStyle = c; g.beginPath(); g.moveTo(x - s * r * 0.8, y); g.quadraticCurveTo(x - s * r, y - h * 0.5, x + Math.sin(t * 7 + d) * s * 0.18, y - h); g.quadraticCurveTo(x + s * r, y - h * 0.5, x + s * r * 0.8, y); g.fill(); }
        g.lineCap = 'round'; g.lineWidth = s * 0.26; g.strokeStyle = '#5c3218'; g.beginPath(); g.moveTo(x - s, y + 3); g.lineTo(x + s, y - s * 0.3); g.moveTo(x + s, y + 3); g.lineTo(x - s, y - s * 0.3); g.stroke();
        for (let i = 0; i < 5; i++) { const q = (t * 0.6 + sorte(i + fx * 10)) % 1; g.globalAlpha = 1 - q; bola(g, x + Math.sin(q * 9 + i) * s, y - s * 2 - q * p * 0.45, 1.6, '#ffd27a'); } g.globalAlpha = 1;
      }
    },
  },
  // ---------- Pipoca Atômica: cinema com pipoca estourando ----------
  pipoca: {
    fixo(g, W, H, p) {
      ceu(g, W, H, [[0, '#1a0a0c'], [0.3, '#5a1716'], [1, '#16080a']]);
      const tx = W * 0.2, tw = W * 0.6, ty = p * 0.16, th = p * 0.62;   // telão
      brilho(g, W / 2, ty + th / 2, W * 0.6, '255,214,150', 0.35); ret(g, tx - 6, ty - 6, tw + 12, th + 12, 8, '#0d0506');
      const l = g.createRadialGradient(W / 2, ty + th * 0.75, 4, W / 2, ty + th * 0.6, tw * 0.6); l.addColorStop(0, '#fff6d8'); l.addColorStop(0.35, '#ffc65c'); l.addColorStop(0.7, '#f0642e'); l.addColorStop(1, '#7c1f1a'); g.fillStyle = l; g.fillRect(tx, ty, tw, th);
      g.save(); g.beginPath(); g.rect(tx, ty, tw, th); g.clip(); g.fillStyle = 'rgba(255,248,226,.9)';   // cogumelo de pipoca
      for (const [dx, dy, r] of [[0, 0.3, 0.17], [-0.13, 0.36, 0.13], [0.13, 0.36, 0.13], [-0.22, 0.42, 0.09], [0.22, 0.42, 0.09], [0, 0.46, 0.12]]) { g.beginPath(); g.arc(W / 2 + dx * th * 1.4, ty + dy * th, r * th * 1.2, 0, TAU); g.fill(); }
      g.beginPath(); g.moveTo(W / 2 - th * 0.09, ty + th * 0.45); g.quadraticCurveTo(W / 2 - th * 0.03, ty + th * 0.8, W / 2 - th * 0.2, ty + th); g.lineTo(W / 2 + th * 0.2, ty + th); g.quadraticCurveTo(W / 2 + th * 0.03, ty + th * 0.8, W / 2 + th * 0.09, ty + th * 0.45); g.fill(); g.restore();
      for (const d of [0, 1]) for (let i = 0; i < 5; i++) { const w = W * 0.045, x = d ? W - (i + 1) * w : i * w, q = g.createLinearGradient(x, 0, x + w, 0); q.addColorStop(0, '#7d1518'); q.addColorStop(0.5, '#d8352f'); q.addColorStop(1, '#6b1013'); g.fillStyle = q; g.fillRect(x, 0, w + 1, p); }
      for (let i = 0; i < 12; i++) { const w = W / 12; g.fillStyle = i % 2 ? '#d8352f' : '#b3201f'; g.beginPath(); g.moveTo(i * w, 0); g.lineTo((i + 1) * w, 0); g.lineTo((i + 1) * w, p * 0.07); g.arc((i + 0.5) * w, p * 0.07, w / 2, 0, Math.PI); g.fill(); }
      chao(g, W, H, p, '#6b1d1b', '#12070a', 'rgba(0,0,0,.22)');
    },
    vivo(g, W, H, p, t, b, k) {
      const n = 14 + Math.round(k * 22);
      for (let i = 0; i < n; i++) { const d = 1.5 + sorte(i) * 1.1, q = ((t + sorte(i + 7) * d) % d) / d, ld = i % 2 ? 1 : -1, x = W * (0.5 + ld * (0.36 + sorte(i + 3) * 0.12)) - ld * q * W * 0.12, y = H * 0.62 - Math.sin(q * Math.PI) * H * (0.28 + sorte(i + 30) * 0.32); pipoca(g, x, y, 4 + sorte(i + 11) * 4, t * 3 + i); }
      for (let i = 0; i < 10; i++) { const on = (i + b.n) % 2 === 0; g.globalAlpha = on ? 1 : 0.35; const fx = i / 9; bola(g, W * (0.22 + fx * 0.56), p * 0.82, 3, '#ffe08a'); } g.globalAlpha = 1;
      brilho(g, W / 2, p * 0.45, W * 0.45, '255,190,90', (1 - b.f) * (0.12 + k * 0.25));
    },
  },
  // ---------- Jeff, Cadê os Vídeos: parede de TVs velhas e fitas VHS ----------
  jeff: {
    fixo(g, W, H, p) {
      ceu(g, W, H, [[0, '#050a10'], [0.3, '#15324a'], [1, '#060c14']]);
      for (const m of tvs(W, p)) { ret(g, m.x, m.y, m.w, m.h, 7, '#2c2622'); ret(g, m.x + 2, m.y + 2, m.w - 4, m.h - 4, 6, '#46392f'); ret(g, m.sx - 2, m.sy - 2, m.sw + 4, m.sh + 4, 7, '#0a0c0f'); for (const d of [0.3, 0.52]) bola(g, m.x + m.w * 0.9, m.y + m.h * d, m.w * 0.035, '#c9b79a'); }
      for (let i = 0; i < 7; i++) { const w = Math.min(W * 0.13, p * 0.34), h = w * 0.2, d = i < 4 ? W * 0.02 : W * 0.98 - w, y = p - (i % 4 + 1) * h; ret(g, d + (sorte(i) - 0.5) * 8, y, w, h - 1, 2, '#11161d'); ret(g, d + w * 0.2 + (sorte(i) - 0.5) * 8, y + h * 0.2, w * 0.6, h * 0.5, 1, ['#f2e7cf', '#ff6a55', '#58c7e0'][i % 3]); }
      brilho(g, W / 2, p * 0.8, W * 0.45, '110,205,255', 0.25);
      chao(g, W, H, p, '#1b3a50', '#05090f', 'rgba(255,255,255,.04)');
    },
    vivo(g, W, H, p, t, b, k) {
      tvs(W, p).forEach((m, i) => {
        const modo = (i + Math.floor(b.n / 4)) % 4; g.save(); g.beginPath(); g.roundRect(m.sx, m.sy, m.sw, m.sh, 5); g.clip();
        if (modo === 0) ['#e8e8e8', '#e6d84a', '#54d3de', '#4fc05c', '#e0594f', '#3a6fd0'].forEach((c, j) => { g.fillStyle = c; g.fillRect(m.sx + j * m.sw / 6, m.sy, m.sw / 6 + 1, m.sh); });
        else if (modo === 1) { g.fillStyle = '#5a6570'; g.fillRect(m.sx, m.sy, m.sw, m.sh); const q = Math.floor(t * 18); for (let j = 0; j < 46; j++) { g.fillStyle = sorte(j + q * 3 + i) > 0.5 ? '#dfe6ec' : '#161c22'; g.fillRect(m.sx + sorte(j * 3 + q + i) * m.sw, m.sy + sorte(j * 7 + q) * m.sh, m.sw * 0.13, 2.4); } }
        else if (modo === 2) { g.fillStyle = '#1446b8'; g.fillRect(m.sx, m.sy, m.sw, m.sh); g.fillStyle = '#fff'; g.font = `900 ${m.sh * 0.26}px monospace`; g.textAlign = 'center'; g.fillText(Math.floor(t * 2) % 2 ? 'SEM FITA' : '▶ PLAY', m.sx + m.sw / 2, m.sy + m.sh * 0.6); }
        else { g.fillStyle = '#101820'; g.fillRect(m.sx, m.sy, m.sw, m.sh); for (let j = 0; j < 7; j++) { const h = m.sh * (0.2 + 0.7 * Math.abs(Math.sin(t * 5 + j * 1.7 + i)) * (1 - b.f * 0.5)); g.fillStyle = j > 4 ? '#ff6a55' : '#58dff0'; g.fillRect(m.sx + (j + 0.2) * m.sw / 7, m.sy + m.sh - h, m.sw / 7 * 0.6, h); } }
        g.fillStyle = 'rgba(0,0,0,.16)'; for (let y = m.sy; y < m.sy + m.sh; y += 3) g.fillRect(m.sx, y, m.sw, 1);
        g.fillStyle = `rgba(255,255,255,${(1 - b.f) * 0.14 * (1 + k)})`; g.fillRect(m.sx, m.sy, m.sw, m.sh); g.restore();
      });
    },
  },
};
function tvs(W, p) {
  const r = [], n = Math.max(4, Math.min(9, Math.round(W / 95))), w = W / n;
  for (let l = 0; l < 3; l++) for (let c = 0; c < n; c++) { const x = c * w + 2 + (l % 2 ? 3 : -2), h = p * 0.235, y = p * 0.06 + l * (h + 3); if (l === 2 && Math.abs(c + 0.5 - n / 2) < 1.1) continue; r.push({ x, y, w: w - 5, h, sx: x + 6, sy: y + 6, sw: (w - 5) * 0.72, sh: h - 13 }); }
  return r;
}
function medMaq(W, p, l) { const w = Math.min(W * 0.26, p * 0.46), h = p * 0.8, x = l ? W - w - W * 0.02 : W * 0.02, y = p - h; return { x, y, w, h, vy: y + h * 0.2, vh: h * 0.48 }; }
function maquina(g, W, p, l) {
  const m = medMaq(W, p, l), cor = l ? '#e8503f' : '#1f9d63'; brilho(g, m.x + m.w / 2, m.y + m.h / 2, m.w * 1.4, l ? '255,110,90' : '80,255,170', 0.28);
  ret(g, m.x, m.y, m.w, m.h, 10, cor); ret(g, m.x + m.w * 0.06, m.y + m.h * 0.03, m.w * 0.88, m.h * 0.13, 6, '#0b2325'); ret(g, m.x + m.w * 0.07, m.vy, m.w * 0.86, m.vh, 4, '#bdf3ec'); ret(g, m.x + m.w * 0.07, m.vy, m.w * 0.86, m.vh, 4, 'rgba(10,60,70,.55)');
  g.save(); g.beginPath(); g.rect(m.x + m.w * 0.07, m.vy, m.w * 0.86, m.vh); g.clip();
  for (let i = 0; i < 12; i++) {   // bichinhos de pelúcia
    const x = m.x + m.w * (0.13 + (i % 6) * 0.15), y = m.vy + m.vh - m.w * (0.07 + Math.floor(i / 6) * 0.13 + sorte(i + l) * 0.03), r = m.w * 0.09, c = ['#ffb84d', '#ff7f92', '#8ed0ff', '#f6efe0', '#a8dd6a'][Math.floor(sorte(i * 5 + l) * 5)];
    bola(g, x - r * 0.65, y - r * 0.75, r * 0.4, c); bola(g, x + r * 0.65, y - r * 0.75, r * 0.4, c); bola(g, x, y, r, c); bola(g, x - r * 0.33, y - r * 0.1, r * 0.13, '#10201f'); bola(g, x + r * 0.33, y - r * 0.1, r * 0.13, '#10201f');
  }
  g.fillStyle = 'rgba(255,255,255,.16)'; g.beginPath(); g.moveTo(m.x + m.w * 0.15, m.vy); g.lineTo(m.x + m.w * 0.35, m.vy); g.lineTo(m.x + m.w * 0.12, m.vy + m.vh); g.lineTo(m.x - m.w * 0.08, m.vy + m.vh); g.fill(); g.restore();
  ret(g, m.x + m.w * 0.12, m.y + m.h * 0.73, m.w * 0.5, m.h * 0.07, 4, '#0b2325'); bola(g, m.x + m.w * 0.28, m.y + m.h * 0.72, m.w * 0.05, '#ffd23f'); bola(g, m.x + m.w * 0.78, m.y + m.h * 0.765, m.w * 0.06, '#ffd23f'); ret(g, m.x + m.w * 0.14, m.y + m.h * 0.86, m.w * 0.36, m.h * 0.1, 3, '#0b2325');
}
function morcego(g, x, y, s, asa) {
  g.fillStyle = '#060a14'; g.save(); g.translate(x, y); g.beginPath(); g.ellipse(0, 0, s * 0.22, s * 0.34, 0, 0, TAU); g.fill();
  for (const l of [-1, 1]) { g.beginPath(); g.moveTo(0, -s * 0.1); g.quadraticCurveTo(l * s * 0.5, -s * (0.35 + asa * 0.4), l * s * 1.15, -s * asa * 0.55); g.quadraticCurveTo(l * s * 0.85, s * 0.02, l * s * 0.72, s * 0.22); g.quadraticCurveTo(l * s * 0.5, 0, l * s * 0.36, s * 0.26); g.quadraticCurveTo(l * s * 0.2, s * 0.1, 0, s * 0.2); g.fill(); g.beginPath(); g.moveTo(l * s * 0.02, -s * 0.25); g.lineTo(l * s * 0.16, -s * 0.55); g.lineTo(l * s * 0.2, -s * 0.18); g.fill(); }
  g.restore();
}
function pipoca(g, x, y, s, a) { const c = Math.cos(a) * s * 0.6, d = Math.sin(a) * s * 0.6; bola(g, x + c, y + d, s * 0.75, '#fff4d2'); bola(g, x - c, y - d, s * 0.7, '#ffe7a8'); bola(g, x - d, y + c, s * 0.72, '#fffaf0'); bola(g, x, y, s * 0.35, '#e8a33c'); }
function nevoa(g, W, p, t, rgb, a) { for (let i = 0; i < 5; i++) { const r = W * (0.22 + sorte(i) * 0.16), x = ((t * 0.012 * (i % 2 ? 1 : -1) + sorte(i + 5) + 2) % 1) * (W + r * 2) - r; brilho(g, x, p * (0.75 + sorte(i + 8) * 0.3), r, rgb, a); } }
function holofotes(g, W, p, t, cores, a) {
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 4; i++) { const ox = W * (0.12 + i * 0.253), ang = Math.sin(t * (0.6 + i * 0.12) + i * 2.1) * 0.42, L = p * 1.6, ex = ox + Math.sin(ang) * L, ey = Math.cos(ang) * L, c = cores[i % cores.length]; const l = g.createLinearGradient(ox, 0, ex, ey); l.addColorStop(0, `rgba(${c},${a})`); l.addColorStop(1, `rgba(${c},0)`); const nx = Math.cos(ang) * 60, ny = -Math.sin(ang) * 60; g.fillStyle = l; g.beginPath(); g.moveTo(ox - 5, 0); g.lineTo(ox + 5, 0); g.lineTo(ex + nx, ey + ny); g.lineTo(ex - nx, ey - ny); g.fill(); }
  g.restore();
}

let cache = null;
export const limparCenario = () => { cache = null; };
export function cenario(g, { W, H, DPR, id, p, t, b, k, energia, plateia, escuro }) {
  const c = CENAS[id] || CENAS.palco, chave = [id, W, H, DPR, Math.round(p), escuro].join();
  if (!cache || cache.chave !== chave) {
    const cv = document.createElement('canvas'); cv.width = W * DPR; cv.height = H * DPR; const x = cv.getContext('2d'); x.scale(DPR, DPR);
    c.fixo(x, W, H, p);
    if (escuro) { x.fillStyle = 'rgba(0,4,14,.32)'; x.fillRect(0, 0, W, H); }
    cache = { chave, cv };
  }
  g.drawImage(cache.cv, 0, 0, W, H);
  g.save(); c.vivo(g, W, H, p, t, b, k); g.restore();
  if (energia) { g.save(); g.globalCompositeOperation = 'lighter'; brilho(g, W / 2, p, W * 0.9, '60,190,255', 0.4 + (1 - b.f) * 0.2); g.restore(); holofotes(g, W, p, t * 2, ['90,210,255', '200,245,255'], 0.5); }
  if (plateia) {   // cabeças na frente, pulando quando o combo esquenta
    g.fillStyle = 'rgba(4,8,16,.92)'; g.strokeStyle = g.fillStyle; g.lineCap = 'round'; g.lineWidth = 6;
    for (let x = -10, i = 0; x < W + 20; x += 24, i++) { const pulo = (1 - b.f) * (2 + k * 10) * (0.6 + sorte(i) * 0.5), y = H - 22 - pulo - (i % 3) * 6; g.beginPath(); g.arc(x, y, 10, 0, TAU); g.ellipse(x, y + 26, 15, 18, 0, 0, TAU); g.fill(); if (k > 0.3 && i % 2 === 0) { const l = i % 4 ? 1 : -1; g.beginPath(); g.moveTo(x + l * 9, y + 14); g.lineTo(x + l * (14 + Math.sin(t * 9 + i) * 4), y - 16 - pulo * 0.6); g.stroke(); } }
  }
}
// capinha da música na lista: o próprio cenário em miniatura
const capas = {};
export function capaDe(id) {
  if (!CENAS[id] || id === 'palco') return null;
  if (!capas[id]) { const cv = document.createElement('canvas'); cv.width = cv.height = 168; const x = cv.getContext('2d'); x.scale(0.7, 0.7); CENAS[id].fixo(x, 240, 240, 198); x.save(); CENAS[id].vivo(x, 240, 240, 198, 2.2, { n: 0, f: 0.2 }, 0.5); x.restore(); capas[id] = cv.toDataURL('image/jpeg', 0.85); }
  return capas[id];
}
