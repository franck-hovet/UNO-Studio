/* UNO Studio Web — éditeur d'organigramme.
 * Reprend le comportement de Node / Socket / Wire / Canvas de V33_main.py :
 *  - mode « Sélection » (cadre de sélection, clic-clic pour relier) et mode « Déplacer » (glisser les blocs)
 *  - sockets entrée/sortie, branches OUI/NON du bloc SI / SINON
 *  - groupes RÉPÉTER (crayon « Choisir »), cadre jaune, cadre de sélection multiple
 *  - liaisons routées, styles de liaison, zoom Ctrl+molette, adapter la vue
 */
(function (root) {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const { normalizedParams, nodeHeight } = root.UnoCodegen;
  const { wirePath, nodeRects, WIRE_DEFAULT } = root.UnoWires;
  const B = () => root.UNO_BLOCKS;
  const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in (attrs || {})) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };

  function detailText(n) { // Node.refresh()
    const p = n.p, k = n.kind, G = (key, d) => (key in p ? p[key] : d);
    if (['button', 'digital_read', 'analog_read'].includes(k)) return `Broche ${G('broche', '2')}  •  ${G('nom', 'valeur')}`;
    if (k === 'ultrasonic') return `TRIG D${G('trig', '7')}  •  ECHO D${G('echo', '6')}`;
    if (k === 'builtin_led') return `LED intégrée  →  ${G('etat', 'HIGH')}`;
    if (k === 'digital_write') return `D${G('broche', '13')}  →  ${G('etat', 'HIGH')}`;
    if (k === 'pwm') return `D${G('broche', '9')}  →  ${G('valeur', '128')}`;
    if (k === 'servo' || k === 'servo_sg90') return `D${G('broche', '9')}  →  ${G('angle', '90')}°`;
    if (k === 'buzzer' || k === 'passive_buzzer') return `D${G('broche', '8')}  •  ${G('frequence', '1000')} Hz`;
    if (k === 'serial_write') return `« ${G('message', 'Bonjour !')} »`;
    if (['if_else', 'if', 'while'].includes(k)) return G('expression', 'digitalRead(2) == HIGH');
    if (k === 'repeat') return `${G('fois', '10')} fois`;
    if (k === 'delay') return `${G('millisecondes', '500')} ms`;
    if (k === 'var_create' || k === 'var_set') return `${G('nom', 'valeur')} = ${G('valeur', '0')}`;
    if (k === 'var_get') return G('nom', 'valeur');
    if (k === 'and' || k === 'or') return `${G('gauche', 'A')}  •  ${G('droite', 'B')}`;
    if (k === 'not') return G('expression', 'A');
    if (k === 'compare') return `${G('gauche', 'valeur')} ${G('operateur', '==')} ${G('droite', 'HIGH')}`;
    if (k === 'timer') return G('nom', 'chronometre');
    if (k === 'membrane_switch') return `4x4 → ${G('touche', 'A')}`;
    if (k === 'joystick') return `X ${G('x', 'A0')} • Y ${G('y', 'A1')} • SW ${G('bouton', '2')}`;
    if (k === 'rotary_encoder') return `CLK ${G('clk', '2')} • DT ${G('dt', '3')}`;
    if (['ir_receiver', 'pir', 'tilt'].includes(k)) return `D${G('broche', '2')}`;
    if (['sound_sensor', 'water_sensor', 'photoresistor', 'thermistor', 'potentiometer'].includes(k)) return `${G('broche', 'A0')} → ${G('nom', 'valeur')}`;
    if (k === 'dht11') return `D${G('broche', '2')} • T / H`;
    if (k === 'gy521') return `I2C ${G('adresse', '0x68')}`;
    if (k === 'rfid') return `SS ${G('ss', '10')} • RST ${G('rst', '9')}`;
    if (k === 'rtc_ds1307') return `I2C ${G('adresse', '0x68')}`;
    if (k === 'lcd1602') return `RS D${G('rs', '12')} • E D${G('e', '11')} • D4-D7 ${G('d4', '5')},${G('d5', '4')},${G('d6', '3')},${G('d7', '2')} • ${G('texte', 'Bonjour !')}`;
    if (k === 'lcd595') return `74HC595 • DS D${G('ds', '4')} • CLK D${G('shcp', '5')} • LATCH D${G('stcp', '6')} • ${G('texte', 'Bonjour !')}`;
    if (k === 'stop_program') return 'Arrête le programme jusqu’au prochain redémarrage';
    if (k === 'restart_program') return String(G('type', 'Recommencer la boucle'));
    if (k === 'max7219') return `DIN ${G('din', '11')} • CS ${G('cs', '10')}`;
    if (k === 'sevenseg1') return `Chiffre ${G('chiffre', '8')}`;
    if (k === 'sevenseg4') return `Nombre ${G('nombre', '1234')}`;
    if (k === 'stepper' || k === 'uln2003_stepper') return `${G('pas', '512')} pas • ${G('vitesse', '8')} ms`;
    if (k === 'l293d') return `Moteur ${G('sens', 'AVANT')} • PWM ${G('vitesse', '200')}`;
    if (['active_buzzer', 'relay', 'fan_motor', 'led'].includes(k)) return `D${G('broche', '8')}`;
    if (k === 'rgb_led') return `R${G('r', '9')} G${G('g', '10')} B${G('b', '11')}`;
    if (k.startsWith('info_')) return G('description', 'Composant matériel');
    if (k === 'custom') return G('description', 'Bloc personnalisé');
    return '';
  }
  const rectsIntersect = (a, b) => a.l < b.r && a.r > b.l && a.t < b.b && a.b > b.t;

  class Editor {
    constructor(svg, host) {
      this.svg = svg; this.host = host || {};
      this.nodes = []; this.wires = []; this.repeatGroups = new Map();
      this.selected = new Set(); this.selectedWire = null;
      this.uidSeq = 0;
      this.moveMode = false; this.pendingLibrary = null; this.pendingSocket = null; this.clickSource = null;
      this.repeatSelectMode = false; this.activeRepeat = null; this.frameRepeat = null; this.repeatFramesAlways = false;
      this.showGrid = true; this.light = false;
      this.view = { s: 1, tx: 0, ty: 0 };
      this._build(); this._bind();
    }
    // ---------- structure SVG ----------
    _build() {
      const svg = this.svg; svg.innerHTML = '';
      const defs = el('defs', {}, svg);
      const pat = el('pattern', { id: 'gridpat', width: 24, height: 24, patternUnits: 'userSpaceOnUse' }, defs);
      this.gridPath = el('path', { d: 'M24 0H0V24', fill: 'none', 'stroke-width': 1 }, pat);
      const grad = el('linearGradient', { id: 'penc', x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
      el('stop', { offset: '0', 'stop-color': '#fcd34d' }, grad); el('stop', { offset: '1', 'stop-color': '#f59e0b' }, grad);
      const grad2 = el('linearGradient', { id: 'penc2', x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
      el('stop', { offset: '0', 'stop-color': '#6ee7b7' }, grad2); el('stop', { offset: '1', 'stop-color': '#10b981' }, grad2);
      this.bg = el('rect', { x: -100000, y: -100000, width: 200000, height: 200000, fill: 'transparent', 'data-bg': 1 }, svg);
      this.gGrid = el('rect', { x: -100000, y: -100000, width: 200000, height: 200000, fill: 'url(#gridpat)', 'pointer-events': 'none' }, null);
      this.vp = el('g', {}, svg);
      this.vp.appendChild(this.gGrid);
      this.gWires = el('g', {}, this.vp); this.gFrames = el('g', { 'pointer-events': 'none' }, this.vp);
      this.gNodes = el('g', {}, this.vp); this.gOver = el('g', { 'pointer-events': 'none' }, this.vp);
      this.rubber = el('rect', { fill: 'rgba(96,165,250,.15)', stroke: '#60a5fa', 'stroke-dasharray': '4 3', display: 'none', 'pointer-events': 'none' }, svg);
      this.applyTheme(false); this.applyView();
    }
    applyTheme(light) {
      this.light = !!light;
      this.bg.setAttribute('fill', light ? '#f4f7fb' : '#080f1c');
      this.gridPath.setAttribute('stroke', light ? '#e1e8f1' : '#111c2d');
      this.gGrid.setAttribute('display', this.showGrid ? '' : 'none');
      this.renderAll();
    }
    setShowGrid(on) { this.showGrid = !!on; this.gGrid.setAttribute('display', on ? '' : 'none'); }
    applyView() { this.vp.setAttribute('transform', `translate(${this.view.tx} ${this.view.ty}) scale(${this.view.s})`); }
    toScene(cx, cy) { const r = this.svg.getBoundingClientRect(); return { x: (cx - r.left - this.view.tx) / this.view.s, y: (cy - r.top - this.view.ty) / this.view.s }; }
    viewCenterScene() { const r = this.svg.getBoundingClientRect(); return this.toScene(r.left + r.width / 2, r.top + r.height / 2); }

    // ---------- nœuds ----------
    nodesInItemOrder() { return this.nodes.slice().reverse(); } // QGraphicsScene.items() : le plus récent d'abord
    addNode(title, kind, cat, params, code, pos, color, opts) {
      const n = { uid: ++this.uidSeq, kind, title, cat, p: normalizedParams(kind, params), code: code || '', x: (pos || [100, 100])[0], y: (pos || [100, 100])[1], w: 250, h: nodeHeight(kind), color: color || null };
      this.nodes.push(n); this._makeNodeEl(n); this.updateWires();
      if (!(opts && opts.silent)) this._changed();
      return n;
    }
    _accent(n) { return n.color || (B().COLORS[n.cat]) || '#64748b'; }
    _makeNodeEl(n) {
      const g = el('g', { 'data-node': n.uid, style: 'cursor:pointer' }, this.gNodes); n.el = g;
      n.parts = {};
      n.parts.body = el('rect', { width: n.w, height: n.h, rx: 10, class: 'node-body' }, g);
      n.parts.border = el('rect', { width: n.w, height: n.h, rx: 10, fill: 'none' }, g);
      n.parts.head = el('path', { d: `M0 32V10A10 10 0 0 1 10 0H${n.w - 10}A10 10 0 0 1 ${n.w} 10V32Z` }, g);
      el('circle', { cx: 16, cy: 16, r: 3.2, fill: '#fff' }, g);
      n.parts.title = el('text', { x: 27, y: 21, fill: '#fff', 'font-size': 12, 'font-weight': 700, 'pointer-events': 'none' }, g);
      n.parts.detail = el('text', { x: 14, y: 55, class: 'node-detail', 'pointer-events': 'none' }, g);
      n.parts.pending = el('rect', { x: 2, y: 2, width: n.w - 4, height: n.h - 4, rx: 9, fill: 'none', stroke: '#38bdf8', 'stroke-width': 3, 'stroke-dasharray': '6 4', display: 'none', 'pointer-events': 'none' }, g);
      if (n.kind === 'if_else') {
        el('text', { x: 70, y: n.h - 8, fill: '#22c55e', 'font-size': 11, 'font-weight': 700, 'pointer-events': 'none' }, g).textContent = 'OUI';
        el('text', { x: 158, y: n.h - 8, fill: '#ef4444', 'font-size': 11, 'font-weight': 700, 'pointer-events': 'none' }, g).textContent = 'NON';
      }
      n.sockets = {};
      const mk = (role, branch, x, y) => { const c = el('circle', { cx: x, cy: y, r: 7, 'stroke-width': 1.5, 'data-sock': role, 'data-branch': branch || '', 'data-node': n.uid, style: 'cursor:crosshair' }, g); n.sockets[role === 'in' ? 'in' : (branch || 'out')] = c; return c; };
      mk('in', null, 0, n.h / 2); mk('out', 'out', n.w, n.h / 2);
      if (n.kind === 'if_else') { mk('out', 'oui', 82, n.h); mk('out', 'non', 168, n.h); }
      if (n.kind === 'repeat') {
        const pg = el('g', { 'data-pencil': n.uid, transform: `translate(${n.w - 106} 4)`, style: 'cursor:pointer' }, g);
        n.parts.pencilBg = el('rect', { width: 98, height: 26, rx: 13, fill: 'url(#penc)', stroke: 'rgba(255,255,255,.85)' }, pg);
        n.parts.pencilIco = el('g', { transform: 'translate(12 6.5) scale(.62)', fill: 'none', stroke: '#1f2937', 'stroke-width': 2.6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'pointer-events': 'none' }, pg);
        n.parts.pencilTxt = el('text', { x: 58, y: 17.5, 'text-anchor': 'middle', 'font-size': 11, 'font-weight': 700, fill: '#1f2937', 'pointer-events': 'none' }, pg);
        n.parts.pencilTxt.textContent = 'Choisir';
      }
      this.renderNode(n);
    }
    renderNode(n) {
      const sel = this.selected.has(n), accent = this._accent(n), light = this.light;
      n.detail = detailText(n);
      n.el.setAttribute('transform', `translate(${n.x} ${n.y})`);
      n.parts.body.setAttribute('fill', light ? '#ffffff' : '#111827'); n.parts.body.setAttribute('stroke', light ? '#c4cedb' : '#334155');
      n.parts.border.setAttribute('stroke', accent); n.parts.border.setAttribute('stroke-width', sel ? 2 : 1);
      n.parts.head.setAttribute('fill', accent);
      n.parts.title.textContent = Array.from(n.title).slice(0, 28).join('');
      n.parts.detail.textContent = Array.from(n.detail).slice(0, 43).join('');
      n.parts.detail.setAttribute('fill', light ? '#475569' : '#cbd5e1');
      n.parts.pending.setAttribute('display', this.clickSource === n ? '' : 'none');
      for (const key in n.sockets) {
        const active = this.pendingSocket && this.pendingSocket.node === n && (this.pendingSocket.branch || 'out') === key;
        n.sockets[key].setAttribute('fill', active ? '#22c55e' : '#0f172a'); n.sockets[key].setAttribute('stroke', '#cbd5e1');
      }
      if (n.kind === 'repeat') {
        const on = this.repeatSelectMode && this.activeRepeat === n;
        n.parts.pencilBg.setAttribute('fill', on ? 'url(#penc2)' : 'url(#penc)'); n.parts.pencilTxt.textContent = on ? 'Terminer' : 'Choisir'; n.parts.pencilIco.innerHTML = (window.UnoIcons.ICONS[on ? 'check' : 'pencil'] || '');
      }
    }
    refreshNode(n) { this.renderNode(n); this.updateWires(); }
    removeNode(n) {
      if (this.clickSource === n) this.clearClickSource();
      for (const w of this.wires.slice()) if (w.from === n || w.to === n) this._removeWireQuiet(w);
      this.repeatGroups.delete(n); for (const g of this.repeatGroups.values()) g.delete(n);
      if (this.frameRepeat === n) this.frameRepeat = null;
      if (this.activeRepeat === n) { this.activeRepeat = null; this.repeatSelectMode = false; }
      this.selected.delete(n); n.el.remove(); this.nodes = this.nodes.filter((x) => x !== n);
      this.updateWires(); this.updateFrames(); this._changed();
    }
    // ---------- liaisons ----------
    sockPos(n, branch) {
      if (branch === 'oui') return { x: n.x + 82, y: n.y + n.h }; if (branch === 'non') return { x: n.x + 168, y: n.y + n.h };
      return { x: n.x + n.w, y: n.y + n.h / 2 };
    }
    connect(a, b, branch) {
      branch = branch || 'out';
      if ((branch === 'oui' || branch === 'non') && a.kind !== 'if_else') return null; // pas de prise : comme Node.sock() -> None
      for (const w of this.wires.slice()) if ((w.from === a && w.branch === branch) || w.to === b) this._removeWireQuiet(w);
      const w = { from: a, to: b, branch, style: Object.assign({}, WIRE_DEFAULT), el: null };
      w.el = el('path', { fill: 'none', 'data-wire': 1, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, this.gWires);
      w.glow = el('path', { fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'pointer-events': 'none', stroke: 'rgba(56,189,248,.4)' }, this.gWires);
      w.hit = el('path', { fill: 'none', stroke: 'transparent', 'stroke-width': 12, 'data-wire': 1, style: 'cursor:pointer' }, this.gWires);
      w.arrow = el('path', { 'pointer-events': 'none' }, this.gWires);
      w.el.__w = w; w.hit.__w = w;
      this.wires.push(w); this.updateWires(); this._changed(); this._msg('Connexion créée.');
      return w;
    }
    _removeWireQuiet(w) {
      this.wires = this.wires.filter((x) => x !== w); w.el.remove(); w.glow.remove(); w.hit.remove(); w.arrow.remove();
      if (this.selectedWire === w) this.selectedWire = null;
    }
    removeWire(w) { this._removeWireQuiet(w); this.updateWires(); this._changed(); }
    applyWireStyle(w) {
      const st = Object.assign({}, WIRE_DEFAULT, w.style || {});
      const color = st.color || (this.light ? '#64748b' : '#94a3b8');
      w.el.setAttribute('stroke', color); w.el.setAttribute('stroke-width', st.width);
      w.el.setAttribute('stroke-dasharray', st.dash === 'dash' ? `${st.width * 4} ${st.width * 2.5}` : st.dash === 'dot' ? `1 ${st.width * 2}` : '');
      w.glow.setAttribute('stroke-width', Number(st.width) + 8); w.glow.setAttribute('display', this.selectedWire === w ? '' : 'none');
      w.arrow.setAttribute('fill', color);
    }
    updateWires() {
      const rects = nodeRects(this.nodes), used = [];
      for (const w of this.wires) {
        w.fromPos = this.sockPos(w.from, w.branch); w.toPos = { x: w.to.x, y: w.to.y + w.to.h / 2 };
        const d = wirePath(w, rects, used);
        w.el.setAttribute('d', d); w.glow.setAttribute('d', d); w.hit.setAttribute('d', d);
        this.applyWireStyle(w);
        const st = Object.assign({}, WIRE_DEFAULT, w.style || {});
        if (st.arrow) {
          const len = w.el.getTotalLength ? w.el.getTotalLength() : 0;
          if (len > 4) {
            const e = w.el.getPointAtLength(len), pb = w.el.getPointAtLength(len * 0.985);
            const ang = Math.atan2(e.y - pb.y, e.x - pb.x), sz = 9 + Number(st.width);
            const p1 = [e.x - sz * Math.cos(ang - 0.45), e.y - sz * Math.sin(ang - 0.45)], p2 = [e.x - sz * Math.cos(ang + 0.45), e.y - sz * Math.sin(ang + 0.45)];
            w.arrow.setAttribute('d', `M${e.x} ${e.y}L${p1[0]} ${p1[1]}L${p2[0]} ${p2[1]}Z`);
          }
        } else w.arrow.setAttribute('d', '');
      }
    }
    // ---------- sélection ----------
    selectedNodes() { return this.nodes.filter((n) => this.selected.has(n)); }
    currentSelection() { return this.selectedWire || this.selectedNodes()[0] || null; }
    clearSelection() { this.selected.clear(); this.selectedWire = null; }
    setSelection(nodes, wire) {
      this.selected = new Set(nodes || []); this.selectedWire = wire || null;
      this.renderAll(true); this.updateFrames();
    }
    renderAll(skipWires) { for (const n of this.nodes) this.renderNode(n); if (!skipWires) this.updateWires(); else for (const w of this.wires) this.applyWireStyle(w); }
    _bboxOf(list) {
      let r = null;
      for (const n of list) { const q = { l: n.x, t: n.y, r: n.x + n.w, b: n.y + n.h }; r = r ? { l: Math.min(r.l, q.l), t: Math.min(r.t, q.t), r: Math.max(r.r, q.r), b: Math.max(r.b, q.b) } : q; }
      return r;
    }
    updateFrames() { // update_selection_frame + _v25_update_repeat_frames
      this.gFrames.innerHTML = '';
      const frame = (rect, stroke, fill, w) => el('rect', { x: rect.l, y: rect.t, width: rect.r - rect.l, height: rect.b - rect.t, fill, stroke, 'stroke-width': w, 'stroke-dasharray': '6 4' }, this.gFrames);
      const shown = this.activeRepeat || (this.frameRepeat && this.nodes.includes(this.frameRepeat) ? this.frameRepeat : null);
      if (this.repeatFramesAlways) {
        for (const [r, grp] of this.repeatGroups) {
          const members = [...grp].filter((n) => this.nodes.includes(n));
          if (!this.nodes.includes(r) || !members.length || r === shown) continue;
          const bb = this._bboxOf(members); bb.l = r.x + r.w / 2; frame({ l: bb.l, t: bb.t - 14, r: bb.r + 14, b: bb.b + 14 }, 'rgba(234,179,8,.6)', 'rgba(234,179,8,.10)', 1.6);
        }
      }
      let repeat = null, group = new Set();
      if (this.activeRepeat) { repeat = this.activeRepeat; group = new Set(this.selectedNodes().filter((n) => n !== repeat)); }
      else if (this.frameRepeat && this.nodes.includes(this.frameRepeat)) { repeat = this.frameRepeat; group = new Set(this.repeatGroups.get(repeat) || []); }
      if (repeat && group.size) {
        const bb = this._bboxOf([...group]); bb.l = repeat.x + repeat.w / 2;
        frame({ l: bb.l, t: bb.t - 14, r: bb.r + 14, b: bb.b + 14 }, 'rgba(234,179,8,.8)', 'rgba(234,179,8,.17)', 2); return;
      }
      const sel = this.selectedNodes();
      if (sel.length >= 2 && !this.activeRepeat && !this.frameRepeat) {
        const bb = this._bboxOf(sel); frame({ l: bb.l - 14, t: bb.t - 14, r: bb.r + 14, b: bb.b + 14 }, 'rgba(96,165,250,.75)', 'rgba(96,165,250,.15)', 2);
      }
    }
    // ---------- RÉPÉTER ----------
    toggleRepeatEdit(r) {
      if (this.repeatSelectMode && this.activeRepeat === r) { this.finishRepeatSelection(true); this.host.repeatEdited && this.host.repeatEdited(); this._msg('Sélection du groupe terminée. Le cadre reste visible.'); return; }
      if (this.repeatSelectMode && this.activeRepeat !== r) this.finishRepeatSelection(true);
      this.repeatSelectMode = true; this.activeRepeat = r; this.frameRepeat = r;
      this.selected = new Set([r, ...(this.repeatGroups.get(r) || [])]); this.selectedWire = null;
      this.svg.style.cursor = 'crosshair'; this.renderAll(true); this.updateFrames(); this.host.selectionChanged && this.host.selectionChanged();
      this._msg('Mode groupe RÉPÉTER : cliquez sur les blocs pour ajouter ou retirer, puis cliquez sur le crayon ou sur le quadrillage pour terminer.');
    }
    finishRepeatSelection(keepFrame) {
      if (this.activeRepeat) {
        const group = new Set(this.selectedNodes().filter((n) => n !== this.activeRepeat));
        this.repeatGroups.set(this.activeRepeat, group);
        this.frameRepeat = group.size ? this.activeRepeat : (keepFrame ? this.frameRepeat : null);
      }
      this.repeatSelectMode = false; this.activeRepeat = null; this.svg.style.cursor = '';
      this.renderAll(true); this.updateFrames(); this._changed();
    }
    // ---------- clic-clic ----------
    clearClickSource() { const n = this.clickSource; this.clickSource = null; if (n) this.renderNode(n); }
    branchForSource(src) {
      if (src.kind !== 'if_else') return null;
      const used = new Set(this.wires.filter((w) => w.from === src && (w.branch === 'oui' || w.branch === 'non')).map((w) => w.branch));
      if (!used.has('oui')) return 'oui'; if (!used.has('non')) return 'non'; return '__full__';
    }
    _clickConnectNode(item) {
      const src = this.clickSource;
      if (!src) { this.clickSource = item; this.renderNode(item); this._msg('Bloc de départ sélectionné. Cliquez sur un autre bloc pour le relier. Échap ou clic sur le fond pour annuler.'); }
      else if (src === item) { this.clearClickSource(); this._msg('Sélection de connexion annulée.'); }
      else {
        const br = this.branchForSource(src);
        if (br === '__full__') { this._msg('Les deux sorties OUI et NON de ce bloc sont déjà utilisées.'); this.clearClickSource(); }
        else { try { this.connect(src, item, br); } finally { this.clearClickSource(); } }
      }
    }
    // ---------- événements ----------
    _bind() {
      const svg = this.svg; let drag = null;
      const touchPoints = new Map();
      let pinchGesture = null;
      const nodeOf = (t) => { const g = t.closest && t.closest('[data-node]'); return g ? this.nodes.find((n) => n.uid === Number(g.getAttribute('data-node'))) : null; };
      const touchPair = () => Array.from(touchPoints.values()).slice(0, 2);
      const touchDistance = (a, b) => Math.max(1, Math.hypot(b.x - a.x, b.y - a.y));
      svg.addEventListener('contextmenu', (e) => {
        e.preventDefault(); const t = e.target;
        if (t.__w) { this.host.wireMenu && this.host.wireMenu(t.__w, e.clientX, e.clientY); return; }
        const n = nodeOf(t); if (n) { this.host.nodeMenu && this.host.nodeMenu(n, e.clientX, e.clientY); return; }
        this.host.canvasMenu && this.host.canvasMenu(e.clientX, e.clientY, this.toScene(e.clientX, e.clientY));
      });
      svg.addEventListener('dblclick', (e) => {
        if (e.target.__w) { this.setSelection([], e.target.__w); this.host.editWire && this.host.editWire(e.target.__w); return; }
        const n = nodeOf(e.target); if (n) this.host.selectionChanged && this.host.selectionChanged();
      });
      svg.addEventListener('pointerdown', (e) => {
        svg.focus({ preventScroll: true }); this.host.hideMenus && this.host.hideMenus();
        if (e.pointerType === 'touch') {
          touchPoints.set(e.pointerId, { x: e.clientX, y: e.clientY });
          if (touchPoints.size >= 2) {
            // Si un geste de sélection/déplacement avait commencé avec le premier doigt, l'arrêter.
            if (drag && drag.type === 'move' && drag.moved) {
              this.updateWires(); this.updateFrames(); this._changed();
            }
            drag = null;
            this.rubber.setAttribute('display', 'none');
            const pair = touchPair(), midX = (pair[0].x + pair[1].x) / 2, midY = (pair[0].y + pair[1].y) / 2;
            const rect = svg.getBoundingClientRect();
            pinchGesture = {
              distance: touchDistance(pair[0], pair[1]),
              scale: this.view.s,
              sceneX: (midX - rect.left - this.view.tx) / this.view.s,
              sceneY: (midY - rect.top - this.view.ty) / this.view.s
            };
            for (const id of touchPoints.keys()) { try { svg.setPointerCapture(id); } catch (x) { /* ignoré */ } }
            e.preventDefault();
            return;
          }
        }
        if (e.button === 1 || (e.button === 0 && e.altKey)) { drag = { type: 'pan', x: e.clientX, y: e.clientY, tx: this.view.tx, ty: this.view.ty }; svg.setPointerCapture(e.pointerId); e.preventDefault(); return; }
        if (e.button !== 0) return;
        const t = e.target, sc = this.toScene(e.clientX, e.clientY), n = nodeOf(t);
        // crayon RÉPÉTER
        const pen = t.closest && t.closest('[data-pencil]');
        if (pen && n) { this.toggleRepeatEdit(n); e.preventDefault(); return; }
        if (this.repeatSelectMode) {
          if (n) {
            if (n === this.activeRepeat) { this.updateFrames(); return; }
            if (this.selected.has(n)) this.selected.delete(n); else this.selected.add(n);
            this.renderAll(true); this.updateFrames(); this.host.selectionChanged && this.host.selectionChanged();
            this._msg(this.selected.has(n) ? 'Bloc ajouté au groupe.' : 'Bloc retiré du groupe.'); return;
          }
          this.finishRepeatSelection(true); this.host.repeatEdited && this.host.repeatEdited(); this._msg('Sélection du groupe terminée.'); return;
        }
        if (this.pendingLibrary) { const d = this.pendingLibrary; this.pendingLibrary = null; svg.style.cursor = ''; this.host.placeRequested && this.host.placeRequested(d, sc); return; }
        // sockets
        if (t.getAttribute && t.getAttribute('data-sock') && n) {
          const role = t.getAttribute('data-sock'), branch = t.getAttribute('data-branch') || 'out';
          if (role === 'out') { const prev = this.pendingSocket; this.pendingSocket = { node: n, branch }; if (prev) this.renderNode(prev.node); this.renderNode(n); this.clearClickSource(); this._msg('Choisis l’entrée du bloc suivant.'); return; }
          if (role === 'in' && this.pendingSocket && n !== this.pendingSocket.node) {
            const ps = this.pendingSocket; this.pendingSocket = null; this.connect(ps.node, n, ps.branch); this.renderNode(ps.node); return;
          }
        }
        if (n && this.pendingSocket && this.pendingSocket.node !== n) { // clic sur le corps du bloc cible
          const ps = this.pendingSocket; this.pendingSocket = null; try { this.connect(ps.node, n, ps.branch); } finally { this.renderNode(ps.node); this.clearClickSource(); }
        }
        if (t.__w) { this.clearClickSource(); this.setSelection([], t.__w); this.host.selectionChanged && this.host.selectionChanged(); this._msg('Liaison sélectionnée. Cliquez sur Supprimer pour la retirer.'); return; }
        if (n) {
          if (this.moveMode) {
            if (!this.selected.has(n)) { if (!(e.ctrlKey || e.shiftKey)) this.selected.clear(); this.selected.add(n); this.selectedWire = null; }
            const grp = this.selectedNodes();
            drag = { type: 'move', sx: sc.x, sy: sc.y, cx: e.clientX, cy: e.clientY, init: new Map(grp.map((m) => [m, { x: m.x, y: m.y }])), node: n, moved: false };
            this.frameRepeat = null; this.renderAll(true); this.updateFrames(); this.host.selectionChanged && this.host.selectionChanged(); svg.setPointerCapture(e.pointerId); return;
          }
          // mode Sélection : sélection + clic-clic
          if (e.ctrlKey || e.shiftKey) { if (this.selected.has(n)) this.selected.delete(n); else this.selected.add(n); }
          else if (!this.selected.has(n)) { this.selected.clear(); this.selected.add(n); }
          this.selectedWire = null; this.frameRepeat = null;
          this._clickConnectNode(n);
          this.renderAll(true); this.updateFrames(); this.host.selectionChanged && this.host.selectionChanged(); return;
        }
        // fond : cadre de sélection
        if (this.clickSource) { this.clearClickSource(); this._msg('Connexion annulée.'); }
        if (this.pendingSocket) { const p = this.pendingSocket; this.pendingSocket = null; this.renderNode(p.node); }
        const keep = e.ctrlKey || e.shiftKey;
        drag = { type: 'rubber', x0: sc.x, y0: sc.y, cx: e.clientX, cy: e.clientY, base: keep ? new Set(this.selected) : new Set(), moved: false };
        if (!keep) { this.selected.clear(); this.selectedWire = null; }
        svg.setPointerCapture(e.pointerId);
      });
      svg.addEventListener('pointermove', (e) => {
        if (e.pointerType === 'touch' && touchPoints.has(e.pointerId)) {
          touchPoints.set(e.pointerId, { x: e.clientX, y: e.clientY });
          if (pinchGesture && touchPoints.size >= 2) {
            const pair = touchPair();
            const distance = touchDistance(pair[0], pair[1]);
            const midX = (pair[0].x + pair[1].x) / 2, midY = (pair[0].y + pair[1].y) / 2;
            const rect = svg.getBoundingClientRect();
            const scale = Math.max(0.2, Math.min(4, pinchGesture.scale * distance / pinchGesture.distance));
            this.view.s = scale;
            this.view.tx = midX - rect.left - pinchGesture.sceneX * scale;
            this.view.ty = midY - rect.top - pinchGesture.sceneY * scale;
            this.applyView();
            e.preventDefault();
            return;
          }
        }
        if (!drag) return;
        if (drag.type === 'pan') { this.view.tx = drag.tx + (e.clientX - drag.x); this.view.ty = drag.ty + (e.clientY - drag.y); this.applyView(); return; }
        const sc = this.toScene(e.clientX, e.clientY);
        if (drag.type === 'move') {
          if (!drag.moved && Math.abs(e.clientX - drag.cx) + Math.abs(e.clientY - drag.cy) <= 4) return;
          drag.moved = true; const dx = sc.x - drag.sx, dy = sc.y - drag.sy;
          for (const [m, i] of drag.init) { m.x = i.x + dx; m.y = i.y + dy; m.el.setAttribute('transform', `translate(${m.x} ${m.y})`); }
          this.updateWires(); this.updateFrames(); return;
        }
        if (drag.type === 'rubber') {
          const x = Math.min(drag.x0, sc.x), y = Math.min(drag.y0, sc.y), w = Math.abs(sc.x - drag.x0), h = Math.abs(sc.y - drag.y0);
          if (!drag.moved && Math.abs(e.clientX - drag.cx) + Math.abs(e.clientY - drag.cy) <= 3) return;
          drag.moved = true;
          const r = this.svg.getBoundingClientRect(), p0 = { x: drag.x0 * this.view.s + this.view.tx, y: drag.y0 * this.view.s + this.view.ty }, p1 = { x: e.clientX - r.left, y: e.clientY - r.top };
          this.rubber.setAttribute('x', Math.min(p0.x, p1.x)); this.rubber.setAttribute('y', Math.min(p0.y, p1.y)); this.rubber.setAttribute('width', Math.abs(p1.x - p0.x)); this.rubber.setAttribute('height', Math.abs(p1.y - p0.y)); this.rubber.setAttribute('display', '');
          const R = { l: x, t: y, r: x + w, b: y + h }; const sel = new Set(drag.base);
          for (const n of this.nodes) if (rectsIntersect(R, { l: n.x, t: n.y, r: n.x + n.w, b: n.y + n.h })) sel.add(n);
          this.selected = sel; this.renderAll(true); this.updateFrames();
        }
      });
      const end = (e) => {
        if (e.pointerType === 'touch') touchPoints.delete(e.pointerId);
        if (pinchGesture) {
          if (touchPoints.size < 2) pinchGesture = null;
          drag = null;
          this.rubber.setAttribute('display', 'none');
          try { svg.releasePointerCapture(e.pointerId); } catch (x) { /* ignoré */ }
          e.preventDefault();
          return;
        }
        if (!drag) return; const d = drag; drag = null; this.rubber.setAttribute('display', 'none');
        try { svg.releasePointerCapture(e.pointerId); } catch (x) { /* ignoré */ }
        if (d.type === 'move') {
          if (!d.moved) { // simple clic : connexion par clic (V27)
            this._clickConnectNode(d.node);
          } else if (this.clickSource) { this.clearClickSource(); this._msg('Connexion annulée : le bloc a été déplacé.'); }
          this.updateWires(); this.updateFrames(); this.renderAll(true); if (d.moved) this._changed(); this.host.selectionChanged && this.host.selectionChanged(); return;
        }
        if (d.type === 'rubber') { this.renderAll(true); this.updateFrames(); this.host.selectionChanged && this.host.selectionChanged(); }
      };
      svg.addEventListener('pointerup', end); svg.addEventListener('pointercancel', end);
      svg.addEventListener('wheel', (e) => {
        e.preventDefault();
        if (e.ctrlKey) { const f = e.deltaY < 0 ? 1.15 : 0.87, r = svg.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top; const ns = Math.min(4, Math.max(0.2, this.view.s * f)), k = ns / this.view.s; this.view.tx = mx - (mx - this.view.tx) * k; this.view.ty = my - (my - this.view.ty) * k; this.view.s = ns; }
        else if (e.shiftKey) this.view.tx -= e.deltaY; else { this.view.ty -= e.deltaY; this.view.tx -= e.deltaX; }
        this.applyView();
      }, { passive: false });
      svg.addEventListener('keydown', (e) => {
        if (e.key === 'Delete') { this.deleteSelection(); e.preventDefault(); return; }
        if (e.key === 'Escape') {
          if (this.pendingLibrary) { this.pendingLibrary = null; svg.style.cursor = ''; this._msg('Placement du bloc annulé.'); }
          else if (this.repeatSelectMode) { this.finishRepeatSelection(true); this.host.repeatEdited && this.host.repeatEdited(); this._msg('Sélection du groupe terminée.'); }
          else if (this.clickSource) { this.clearClickSource(); this._msg('Connexion annulée.'); }
          else if (this.pendingSocket) { const p = this.pendingSocket; this.pendingSocket = null; this.renderNode(p.node); }
        }
      });
      // dépôt depuis la bibliothèque (glisser-déposer)
      svg.addEventListener('dragover', (e) => { e.preventDefault(); });
      svg.addEventListener('drop', (e) => {
        e.preventDefault(); let d; try { d = JSON.parse(e.dataTransfer.getData('text/plain')); } catch (x) { return; }
        this.pendingLibrary = null; svg.style.cursor = ''; this.host.placeRequested && this.host.placeRequested(d, this.toScene(e.clientX, e.clientY));
      });
    }
    setPendingLibraryBlock(d) { this.pendingLibrary = d; this.svg.style.cursor = 'crosshair'; this._msg(`Bloc sélectionné dans la bibliothèque : ${d.title || 'Bloc'}. Cliquez dans l’organigramme pour le placer.`); }
    deleteSelection() {
      const wires = this.selectedWire ? [this.selectedWire] : [], nodes = this.selectedNodes();
      for (const w of wires) this.removeWire(w);
      for (const n of nodes) this.removeNode(n);
      this.updateFrames();
      if (wires.length && !nodes.length) this._msg('Liaison supprimée.'); else if (nodes.length) this._msg('Bloc supprimé.');
      this.host.selectionChanged && this.host.selectionChanged();
    }
    fitAll() {
      const r = this.svg.getBoundingClientRect(); if (!this.nodes.length || !r.width) { this.view = { s: 1, tx: 0, ty: 0 }; this.applyView(); return; }
      const bb = this._bboxOf(this.nodes); const m = 80, w = bb.r - bb.l + 2 * m, h = bb.b - bb.t + 2 * m;
      const s = Math.min(r.width / w, r.height / h); this.view.s = Math.max(0.2, Math.min(4, s));
      this.view.tx = (r.width - (bb.r - bb.l) * this.view.s) / 2 - bb.l * this.view.s; this.view.ty = (r.height - (bb.b - bb.t) * this.view.s) / 2 - bb.t * this.view.s; this.applyView();
    }
    clear() { for (const n of this.nodes) n.el.remove(); for (const w of this.wires) { w.el.remove(); w.glow.remove(); w.hit.remove(); w.arrow.remove(); } this.nodes = []; this.wires = []; this.repeatGroups = new Map(); this.selected = new Set(); this.selectedWire = null; this.frameRepeat = null; this.activeRepeat = null; this.repeatSelectMode = false; this.clickSource = null; this.pendingSocket = null; this.gFrames.innerHTML = ''; }
    graph() { return { nodes: this.nodesInItemOrder(), wires: this.wires, repeatGroups: this.repeatGroups, selected: this.selected }; }
    _changed() { if (this.host.changed) this.host.changed(); }
    _msg(t) { if (this.host.message) this.host.message(t); }
  }
  root.UnoEditor = { Editor, detailText };
})(window);
