/* UNO Studio Web — générateur de schéma électronique V37 (portage navigateur).
 * Construit les composants à partir des blocs, affecte/édite les broches et signale les conflits.
 * La simulation matérielle/C++ complète n'est pas incluse dans ce module.
 */
(function (root) {
  'use strict';

  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const DIGITAL = Array.from({ length: 14 }, (_, i) => String(i));
  const ANALOG = Array.from({ length: 6 }, (_, i) => `A${i}`);
  const ALL_PINS = [...DIGITAL, ...ANALOG];
  const COLORS = ['#e879f9', '#60a5fa', '#f59e0b', '#34d399', '#f87171', '#a78bfa', '#22d3ee', '#fb7185', '#a3e635', '#fbbf24'];

  // Portage de _v34_spec() depuis V37_main.py.
  const SPECS = {
    led: ['led', 'LED', [['Anode', 'sig', 'broche']]],
    builtin_led: ['led', 'LED intégrée (L)', [['Anode', 'sig', null, '13']]],
    digital_write: ['led', 'Sortie numérique', [['Sortie', 'sig', 'broche']]],
    pwm: ['led', 'Sortie PWM', [['Sortie', 'sig', 'broche']]],
    button: ['button', 'Bouton poussoir', [['Signal', 'sig', 'broche']]],
    digital_read: ['button', 'Entrée numérique', [['Signal', 'sig', 'broche']]],
    tilt: ['tilt', 'Interrupteur à bille', [['Signal', 'sig', 'broche']]],
    potentiometer: ['pot', 'Potentiomètre 10 kΩ', [['Curseur', 'sig', 'broche']]],
    analog_read: ['pot', 'Entrée analogique', [['Curseur', 'sig', 'broche']]],
    photoresistor: ['ldr', 'Photorésistance', [['Signal', 'sig', 'broche']]],
    thermistor: ['ntc', 'Thermistance NTC', [['Signal', 'sig', 'broche']]],
    sound_sensor: ['module', 'Capteur de son', [['VCC', 'vcc'], ['AO', 'sig', 'broche'], ['GND', 'gnd']]],
    water_sensor: ['module', 'Capteur d’eau', [['VCC', 'vcc'], ['S', 'sig', 'broche'], ['GND', 'gnd']]],
    pir: ['module', 'PIR HC-SR501', [['VCC', 'vcc'], ['OUT', 'sig', 'broche'], ['GND', 'gnd']]],
    ir_receiver: ['module', 'Récepteur IR', [['VCC', 'vcc'], ['OUT', 'sig', 'broche'], ['GND', 'gnd']]],
    dht11: ['dht', 'DHT11', [['VCC', 'vcc'], ['DATA', 'sig', 'broche'], ['GND', 'gnd']]],
    ultrasonic: ['sonar', 'HC-SR04', [['VCC', 'vcc'], ['TRIG', 'sig', 'trig'], ['ECHO', 'sig', 'echo'], ['GND', 'gnd']]],
    joystick: ['joystick', 'Joystick', [['VCC', 'vcc'], ['VRx', 'sig', 'x'], ['VRy', 'sig', 'y'], ['SW', 'sig', 'bouton'], ['GND', 'gnd']]],
    rotary_encoder: ['encoder', 'Encodeur rotatif', [['VCC', 'vcc'], ['CLK', 'sig', 'clk'], ['DT', 'sig', 'dt'], ['SW', 'sig', 'sw'], ['GND', 'gnd']]],
    membrane_switch: ['module', 'Clavier 4×4', [...[1,2,3,4].map((i) => [`R${i}`, 'sig', `r${i}`]), ...[1,2,3,4].map((i) => [`C${i}`, 'sig', `c${i}`])]],
    servo_sg90: ['servo', 'Servomoteur SG90', [['5V', 'vcc'], ['SIG', 'sig', 'broche'], ['GND', 'gnd']]],
    active_buzzer: ['buzzer', 'Buzzer actif', [['+', 'sig', 'broche']]],
    passive_buzzer: ['buzzer', 'Buzzer passif', [['+', 'sig', 'broche']]],
    relay: ['relay', 'Relais 5 V', [['VCC', 'vcc'], ['IN', 'sig', 'broche'], ['GND', 'gnd']]],
    fan_motor: ['motor', 'Moteur / ventilateur', [['Commande', 'sig', 'broche']]],
    rgb_led: ['rgb', 'LED RVB', [['R', 'sig', 'r'], ['G', 'sig', 'g'], ['B', 'sig', 'b']]],
    lcd1602: ['lcd', 'LCD 1602', [['RS','sig','rs'],['E','sig','e'],['D4','sig','d4'],['D5','sig','d5'],['D6','sig','d6'],['D7','sig','d7'],['VCC','vcc'],['GND','gnd']]],
    lcd595: ['lcd', 'LCD 1602 + 74HC595', [['DS','sig','ds'],['SH_CP','sig','shcp'],['ST_CP','sig','stcp'],['VCC','vcc'],['GND','gnd']]],
    max7219: ['max7219', 'MAX7219', [['DIN','sig','din'],['CLK','sig','clk'],['CS','sig','cs'],['VCC','vcc'],['GND','gnd']]],
    sevenseg1: ['seg7', 'Afficheur 7 segments', [...'abcdefg'.split('').map((x) => [x.toUpperCase(),'sig',x]), ['DP','sig','dp']]],
    sevenseg4: ['seg4', 'Afficheur 4 × 7 segments', [...'abcdefg'.split('').map((x) => [x.toUpperCase(),'sig',x]), ['DP','sig','dp'], ...[1,2,3,4].map((i) => [`D${i}`,'sig',`d${i}`])]],
    stepper: ['stepper', 'Moteur pas à pas', [...[1,2,3,4].map((i) => [`IN${i}`,'sig',`in${i}`]), ['VCC','vcc'], ['GND','gnd']]],
    uln2003_stepper: ['stepper', 'Moteur pas à pas ULN2003', [...[1,2,3,4].map((i) => [`IN${i}`,'sig',`in${i}`]), ['VCC','vcc'], ['GND','gnd']]],
    l293d: ['l293d', 'Pont en H L293D', [['IN1','sig','in1'],['IN2','sig','in2'],['EN','sig','enable'],['VCC','vcc'],['GND','gnd']]],
    rfid: ['module', 'RFID RC522', [['SDA','sig','ss'],['RST','sig','rst'],['MOSI','sig',null,'11'],['MISO','sig',null,'12'],['SCK','sig',null,'13'],['3.3V','vcc'],['GND','gnd']]],
    rtc_ds1307: ['module', 'RTC DS1307', [['SDA','sig',null,'A4'],['SCL','sig',null,'A5'],['VCC','vcc'],['GND','gnd']]],
    gy521: ['module', 'GY-521 (MPU6050)', [['SDA','sig',null,'A4'],['SCL','sig',null,'A5'],['VCC','vcc'],['GND','gnd']]]
  };

  function studio() { return root.UnoStudio || null; }
  function canonicalPin(value) {
    if (value === undefined || value === null || value === '') return '';
    let v = String(value).trim().toUpperCase();
    if (v === 'LED_BUILTIN') return '13';
    if (/^D\d+$/.test(v)) v = v.slice(1);
    if (/^A[0-5]$/.test(v)) return v;
    if (/^\d+$/.test(v) && Number(v) >= 0 && Number(v) <= 13) return String(Number(v));
    return '';
  }
  function displayPin(pin) {
    if (!pin) return 'Non branché';
    return /^A/.test(pin) ? pin : `D${pin}`;
  }
  function normalized(node) {
    try { return root.UnoCodegen?.normalizedParams(node.kind, node.p) || node.p || {}; }
    catch (_) { return node.p || {}; }
  }
  function collectUnits() {
    const s = studio();
    if (!s?.editor) return [];
    const nodes = [...(s.editor.nodes || [])].sort((a,b) => (a.y-b.y) || (a.x-b.x));
    const used = new Set();
    const units = [];
    let lcdAdded = false;

    for (const node of nodes) {
      // La LED intégrée (L) est dessinée directement sur la carte UNO, comme dans V37.
      if (node.kind === 'builtin_led') continue;
      const spec = SPECS[node.kind];
      if (!spec) continue;
      if (spec[0] === 'lcd') {
        if (lcdAdded) continue;
        lcdAdded = true;
      }
      const p = normalized(node);
      const terms = spec[2].map(([label, role, key, fixed]) => {
        const pin = role === 'sig' ? (fixed !== undefined ? canonicalPin(fixed) : canonicalPin(key ? p[key] : '')) : (role === 'vcc' ? '5V' : 'GND');
        if (role === 'sig' && pin) used.add(pin);
        return { label, role, key: key || null, pin, fixed: fixed !== undefined, node };
      });
      units.push({ type: spec[0], title: node.title || spec[1], kind: node.kind, node, terms, color: node.kind === 'led' ? ({ rouge:'#ef4444',vert:'#22c55e',bleu:'#3b82f6',jaune:'#facc15',orange:'#f97316',blanc:'#f8fafc' }[String(p.couleur || 'rouge').toLowerCase()] || '#ef4444') : null, inferred: false });
    }

    // Ajoute les broches utilisées en code manuel mais absentes des blocs, comme V37.
    const code = s.S?.lastCode || $('#code')?.textContent || '';
    const addInferred = (method, role, title) => {
      const re = new RegExp(`${method}\\s*\\(\\s*(\\w+)`, 'g');
      let m;
      while ((m = re.exec(code))) {
        const pin = canonicalPin(m[1]);
        if (!pin || used.has(pin) || ['0','1'].includes(pin)) continue;
        used.add(pin);
        units.push({ type: role === 'out' ? 'led' : 'button', title: `${title} ${displayPin(pin)} (code)`, kind: 'manual', node: null, terms: [{ label: role === 'out' ? 'Sortie' : 'Entrée', role: 'sig', key: null, pin, fixed: true, node: null }], inferred: true });
      }
    };
    addInferred('digitalWrite', 'out', 'Sortie');
    addInferred('analogWrite', 'out', 'PWM');
    addInferred('tone', 'out', 'Buzzer');
    addInferred('digitalRead', 'in', 'Entrée');
    addInferred('analogRead', 'in', 'Analogique');
    return units;
  }

  function diagnostics(units) {
    const owners = new Map();
    const problems = [];
    for (const u of units) {
      for (const t of u.terms) {
        if (t.role !== 'sig') continue;
        if (!t.pin) {
          problems.push({ type:'warn', text:`${u.title} : borne ${t.label} non affectée.` });
          continue;
        }
        if (!owners.has(t.pin)) owners.set(t.pin, []);
        owners.get(t.pin).push(`${u.title} (${t.label})`);
      }
    }
    for (const [pin, list] of owners) {
      if (list.length > 1) problems.push({ type:'error', text:`Broche ${displayPin(pin)} partagée : ${list.join(' + ')}.` });
    }
    return { problems, owners };
  }

  function contextDescription(units, diag) {
    const lines = ['Carte : Arduino UNO.'];
    for (const u of units) {
      lines.push(`- ${u.title} : ${u.terms.map((t) => `${t.label} → ${t.role === 'vcc' ? '+5 V' : t.role === 'gnd' ? 'GND' : displayPin(t.pin)}`).join(', ')}${u.inferred ? ' [déduit du code]' : ''}`);
    }
    if (diag.problems.length) lines.push('Problèmes : ' + diag.problems.map((p) => p.text).join(' ; '));
    else lines.push('Aucun conflit de broche ou signal non affecté détecté par les contrôles simples.');
    return lines.join('\n');
  }

  let rootEl = null;
  let currentStyle = 'electric';
  let currentUnits = [];

  function pinY(pin, height) {
    if (pin === '5V') return height - 68;
    if (pin === 'GND') return height - 38;
    if (/^A/.test(pin)) return 103 + Number(pin.slice(1)) * 29;
    return 102 + Number(pin) * 17;
  }
  function pinX(pin) { return /^A/.test(pin) || ['5V','GND'].includes(pin) ? 300 : 34; }
  function pinColor(pin) {
    if (pin === '5V') return '#ef4444';
    if (pin === 'GND') return '#64748b';
    const n = /^A/.test(pin) ? Number(pin.slice(1)) + 14 : Number(pin);
    return COLORS[(Number.isFinite(n) ? n : 0) % COLORS.length];
  }

  function renderSVG(units) {
    const rowHeights = units.map((u) => Math.max(100, 54 + u.terms.length * 25));
    const total = rowHeights.reduce((a,b) => a+b, 0) + Math.max(0, units.length - 1) * 24;
    const height = Math.max(470, total + 110);
    const boardTop = 34, boardBottom = height - 25;
    const wires = [];
    const cards = [];
    let cardY = 44;

    units.forEach((unit, index) => {
      const h = rowHeights[index];
      const terminalYs = unit.terms.map((t, i) => cardY + 45 + i * 25);
      unit.terms.forEach((term, i) => {
        if (!term.pin) return;
        const sx = pinX(term.pin), sy = pinY(term.pin, height), ex = 570, ey = terminalYs[i];
        const color = term.role === 'vcc' ? '#ef4444' : term.role === 'gnd' ? '#64748b' : pinColor(term.pin);
        const dash = term.role === 'gnd' ? ' stroke-dasharray="5 4"' : '';
        wires.push(`<path d="M ${sx} ${sy} C ${sx+95} ${sy}, ${ex-110} ${ey}, ${ex} ${ey}" fill="none" stroke="${color}" stroke-width="2.2"${dash} opacity=".88"/><circle cx="${ex}" cy="${ey}" r="3.5" fill="${color}"/>`);
      });
      const fill = currentStyle === 'electric' ? '#f8fafc' : '#1e293b';
      const ink = currentStyle === 'electric' ? '#0f172a' : '#e2e8f0';
      const sub = currentStyle === 'electric' ? '#475569' : '#94a3b8';
      const terminalText = unit.terms.map((t, i) => {
        const y = 44 + i * 25;
        const col = t.role === 'vcc' ? '#ef4444' : t.role === 'gnd' ? '#64748b' : (t.pin ? pinColor(t.pin) : '#ef4444');
        return `<circle cx="0" cy="${y-4}" r="4" fill="${col}"/><text x="14" y="${y}" fill="${ink}" font-size="12">${esc(t.label)}</text><text x="258" y="${y}" text-anchor="end" fill="${sub}" font-size="11">${esc(t.role === 'vcc' ? '+5 V' : t.role === 'gnd' ? 'GND' : displayPin(t.pin))}</text>`;
      }).join('');
      cards.push(`<g transform="translate(570 ${cardY})"><rect x="0" y="0" width="310" height="${h}" rx="12" fill="${fill}" stroke="${unit.inferred ? '#64748b' : '#3b82f6'}" stroke-width="1.7"/><text x="14" y="23" fill="${ink}" font-size="13" font-weight="700">${esc(unit.title)}</text><g transform="translate(13 39)">${terminalText}</g>${unit.inferred ? `<text x="296" y="23" text-anchor="end" fill="${sub}" font-size="9">CODE</text>` : ''}</g>`);
      cardY += h + 24;
    });

    const digitalPins = DIGITAL.map((p, i) => `<g><circle cx="34" cy="${102+i*17}" r="4" fill="${pinColor(p)}"/><text x="48" y="${106+i*17}" fill="#e2e8f0" font-size="10">D${p}</text></g>`).join('');
    const analogPins = ANALOG.map((p, i) => `<g><circle cx="300" cy="${103+i*29}" r="4" fill="${pinColor(p)}"/><text x="287" y="${107+i*29}" text-anchor="end" fill="#e2e8f0" font-size="10">${p}</text></g>`).join('');
    const powerPins = `<g><circle cx="300" cy="${height-68}" r="4" fill="#ef4444"/><text x="287" y="${height-64}" text-anchor="end" fill="#e2e8f0" font-size="10">5V</text><circle cx="300" cy="${height-38}" r="4" fill="#94a3b8"/><text x="287" y="${height-34}" text-anchor="end" fill="#e2e8f0" font-size="10">GND</text></g>`;
    const board = `<g><rect x="20" y="${boardTop}" width="300" height="${boardBottom-boardTop}" rx="16" fill="#163c35" stroke="#4b8f79" stroke-width="2"/><rect x="75" y="${boardTop+22}" width="190" height="${boardBottom-boardTop-44}" rx="10" fill="#1f2937" stroke="#64748b"/><text x="170" y="${boardTop+48}" text-anchor="middle" fill="#f8fafc" font-size="17" font-weight="700">ARDUINO</text><text x="170" y="${boardTop+70}" text-anchor="middle" fill="#94a3b8" font-size="12">UNO R3</text><rect x="120" y="${boardTop+95}" width="100" height="65" rx="5" fill="#0b1220" stroke="#64748b"/><text x="170" y="${boardTop+132}" text-anchor="middle" fill="#cbd5e1" font-size="11">ATmega328P</text><text x="34" y="${boardTop+86}" fill="#cbd5e1" font-size="9">NUMÉRIQUE</text><text x="287" y="${boardTop+86}" text-anchor="end" fill="#cbd5e1" font-size="9">ANALOGIQUE</text>${digitalPins}${analogPins}${powerPins}<text x="170" y="${boardBottom-10}" text-anchor="middle" fill="#cbd5e1" font-size="10">DESSIN FONCTIONNEL · NON À L'ÉCHELLE</text></g>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 ${height}" role="img" aria-label="Schéma Arduino UNO généré depuis les blocs">${currentStyle === 'electric' ? '<rect width="920" height="100%" fill="#f1f5f9"/>' : '<rect width="920" height="100%" fill="#0b1220"/>'}${board}${wires.join('')}${cards.join('')}</svg>`;
  }

  function renderEditors(units) {
    const options = ['<option value="">— Non affectée —</option>', ...ALL_PINS.map((pin) => `<option value="${esc(pin)}">${esc(displayPin(pin))}</option>`)].join('');
    return units.map((u, ui) => `<section class="uno-schematic-unit"><header><b>${esc(u.title)}</b><span>${u.inferred ? 'Déduit du code' : esc(u.kind)}</span></header><div class="uno-schematic-term-grid">${u.terms.map((t, ti) => `<label><span>${esc(t.label)}</span>${t.role === 'sig' && t.key && !t.fixed && u.node ? `<select data-unit="${ui}" data-term="${ti}">${options}</select>` : `<output>${esc(t.role === 'vcc' ? '+5 V' : t.role === 'gnd' ? 'GND' : displayPin(t.pin))}</output>`}</label>`).join('')}</div></section>`).join('');
  }

  function open() {
    if (!studio()?.editor) {
      alert('L’éditeur UNO Studio n’est pas encore initialisé. Recharge la page puis réessaie.');
      return;
    }
    close();
    const savedStyle = String(studio()?.S?.prefs?.schema_style || 'Électricien').toLowerCase();
    currentStyle = savedStyle.startsWith('él') || savedStyle.startsWith('elec') ? 'electric' : 'visual';
    currentUnits = collectUnits();
    const diag = diagnostics(currentUnits);
    rootEl = document.createElement('div');
    rootEl.className = 'uno-feature-overlay uno-schematic-overlay';
    rootEl.innerHTML = `
      <section class="uno-feature-dialog uno-schematic-dialog" role="dialog" aria-modal="true" aria-label="Générateur de schéma électronique">
        <header><div><h2>Générateur de schéma électronique</h2><p>Schéma construit depuis les blocs et le code Arduino du projet.</p></div><button type="button" class="sq" data-close aria-label="Fermer">×</button></header>
        <div class="uno-schematic-toolbar">
          <label>Style<select id="uno-schematic-style"><option value="electric">Électricien</option><option value="visual">Visuel</option></select></label>
          <button type="button" data-refresh>Actualiser depuis le projet</button>
          <button type="button" data-export>Exporter SVG</button>
          <button type="button" data-ai>Analyser le câblage avec l’IA</button>
        </div>
        <div class="uno-schematic-body">
          <div class="uno-schematic-diagram" id="uno-schematic-diagram"></div>
          <aside class="uno-schematic-side"><section class="uno-schematic-diagnostics" id="uno-schematic-diagnostics"></section><h3>Affectation des broches</h3><div id="uno-schematic-editors"></div><p class="uno-schematic-note">Les modifications de broches sont reportées dans les blocs du projet et le code Arduino est régénéré. Le dessin est fonctionnel et non à l’échelle.</p><div class="uno-schematic-simulation"><b>Simulation interactive</b><span>Le simulateur C++ de la version Windows n’est pas encore porté dans le navigateur. Ce module fournit le schéma, l’édition des broches et les diagnostics.</span></div></aside>
        </div>
      </section>`;
    document.body.appendChild(rootEl);
    render();
    rootEl.addEventListener('click', onClick);
    rootEl.addEventListener('change', onChange);
    rootEl.addEventListener('click', (e) => { if (e.target === rootEl) close(); });
    rootEl.querySelector('[data-close]').addEventListener('click', close);
    rootEl.querySelector('#uno-schematic-style').value = currentStyle;
    document.addEventListener('keydown', escClose);
  }

  function render() {
    if (!rootEl) return;
    currentUnits = collectUnits();
    const diag = diagnostics(currentUnits);
    $('#uno-schematic-diagram', rootEl).innerHTML = renderSVG(currentUnits);
    $('#uno-schematic-editors', rootEl).innerHTML = renderEditors(currentUnits);
    for (const select of rootEl.querySelectorAll('select[data-unit]')) {
      const u = currentUnits[Number(select.dataset.unit)];
      const term = u?.terms[Number(select.dataset.term)];
      select.value = term?.pin || '';
    }
    const problems = $('#uno-schematic-diagnostics', rootEl);
    if (!diag.problems.length) {
      problems.innerHTML = `<div class="uno-schematic-ok">✓ Aucun conflit détecté parmi les broches connues.</div>`;
    } else {
      problems.innerHTML = `<div class="uno-schematic-problems"><b>${diag.problems.length} point(s) à vérifier</b>${diag.problems.map((p) => `<div class="${p.type}">${p.type === 'error' ? '⚠' : '•'} ${esc(p.text)}</div>`).join('')}</div>`;
    }
    if (!currentUnits.length) {
      $('#uno-schematic-diagram', rootEl).innerHTML = '<div class="uno-schematic-empty">Aucun composant électronique reconnu.<br>Ajoute des blocs de capteurs ou de sorties à ton organigramme.</div>';
    }
  }

  function onClick(e) {
    const action = e.target.closest('[data-refresh],[data-export],[data-ai]');
    if (!action) return;
    if (action.hasAttribute('data-refresh')) { render(); return; }
    if (action.hasAttribute('data-export')) { exportSVG(); return; }
    if (action.hasAttribute('data-ai')) {
      if (!root.UnoAI) { alert('Le module Assistant IA n’est pas disponible.'); return; }
      const d = diagnostics(currentUnits);
      root.UnoAI.openPanel();
      root.UnoAI.ask('Analyse ce schéma Arduino : vérifie les conflits de broches, les alimentations, les connexions manquantes et les précautions de câblage. Ne modifie pas automatiquement le projet.', contextDescription(currentUnits, d)).catch((error) => console.warn(error));
    }
  }

  function onChange(e) {
    if (e.target.id === 'uno-schematic-style') {
      currentStyle = e.target.value;
      const state = studio();
      if (state?.S?.prefs) {
        state.S.prefs.schema_style = currentStyle === 'electric' ? 'Électricien' : 'Visuel';
        try {
          const prefs = JSON.parse(localStorage.getItem('uno.prefs') || '{}');
          prefs.schema_style = state.S.prefs.schema_style;
          localStorage.setItem('uno.prefs', JSON.stringify(prefs));
        } catch (_) {}
      }
      render();
      return;
    }
    const select = e.target.closest('select[data-unit][data-term]');
    if (!select) return;
    const u = currentUnits[Number(select.dataset.unit)];
    const term = u?.terms[Number(select.dataset.term)];
    if (!u?.node || !term?.key) return;
    const raw = select.value;
    u.node.p[term.key] = raw;
    try {
      studio().editor.refreshNode(u.node);
      studio().editor._changed();
      studio().generate();
      root.dispatchEvent(new CustomEvent('uno-schematic-pin-changed', { detail: { kind: u.kind, key: term.key, pin: raw } }));
      render();
    } catch (error) {
      console.error('Modification de broche impossible :', error);
      alert('Impossible de modifier cette broche : ' + error.message);
    }
  }

  function exportSVG() {
    const svg = $('#uno-schematic-diagram svg', rootEl);
    if (!svg) { alert('Aucun schéma à exporter.'); return; }
    const blob = new Blob([new XMLSerializer().serializeToString(svg)], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'UNO-Studio-schema-electronique.svg';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
  }

  function escClose(e) { if (e.key === 'Escape') close(); }
  function close() {
    if (rootEl) rootEl.remove();
    rootEl = null;
    document.removeEventListener('keydown', escClose);
  }

  root.UnoSchematic = {
    open,
    close,
    refresh: render,
    getUnits: () => collectUnits().map((u) => ({ kind: u.kind, title: u.title, terminals: u.terms.map((t) => ({ label: t.label, role: t.role, pin: t.pin })) })),
    getDescription: () => { const units = collectUnits(); return contextDescription(units, diagnostics(units)); }
  };
})(window);
