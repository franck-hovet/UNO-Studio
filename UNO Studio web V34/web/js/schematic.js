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
  const stagedPins = new Map();
  let isDirty = false;
  let simSpeed = '1';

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

  function componentGlyph(type, ink, sub) {
    const line = `stroke="${ink}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"`;
    const muted = `stroke="${sub}" stroke-width="1.2" fill="none"`;
    const shell = `<rect x="0" y="0" width="45" height="27" rx="5" fill="${currentStyle === 'electric' ? '#e2e8f0' : '#334155'}" stroke="${sub}" stroke-width=".8"/>`;
    const symbols = {
      led: `<path d="M7 13h8m0-7v14m0-14 12 7-12 7" ${line}/><path d="M25 5l5-4m-2 8 6-4" ${muted}/><path d="M25 22l5 4" ${muted}/><path d="M7 9v8" ${muted}/>`,
      button: `<path d="M5 18h10l10-9m0 0h9m-18 9v-5" ${line}/><circle cx="5" cy="18" r="2" fill="${sub}"/>`,
      pot: `<path d="M5 18l5-9 5 9 5-9 5 9 5-9" ${line}/><path d="M21 3l-2 5m2-5 3 3" ${muted}/>`,
      tilt: `<path d="M7 18h10l8-8" ${line}/><circle cx="26" cy="9" r="2.5" fill="${sub}"/>`,
      sonar: `<circle cx="13" cy="13" r="7" ${line}/><circle cx="31" cy="13" r="7" ${line}/><path d="M13 2v3m18-3v3" ${muted}/>`,
      dht: `<rect x="13" y="5" width="19" height="17" rx="4" ${line}/><path d="M18 10h9m-9 5h9" ${muted}/>`,
      servo: `<circle cx="22" cy="14" r="8" ${line}/><path d="M22 14L31 5" stroke="#ef4444" stroke-width="2.4" stroke-linecap="round"/>`,
      lcd: `<rect x="5" y="5" width="35" height="17" rx="2" fill="#a3e635" stroke="#365314"/><path d="M9 10h27M9 16h27" stroke="#365314" stroke-width="1.2"/>`,
      rgb: `<circle cx="11" cy="14" r="5" fill="#ef4444"/><circle cx="23" cy="14" r="5" fill="#22c55e"/><circle cx="35" cy="14" r="5" fill="#3b82f6"/>`,
      buzzer: `<path d="M7 10h7l8-5v17l-8-5H7z" ${line}/><path d="M26 9q7 5 0 10m4-14q11 9 0 18" ${muted}/>`,
      relay: `<rect x="5" y="5" width="35" height="17" rx="3" ${line}/><path d="M10 14h7l5-5 6 10 5-5h3" ${muted}/>`,
      motor: `<circle cx="22" cy="13" r="9" ${line}/><text x="22" y="17" text-anchor="middle" fill="${ink}" font-size="11" font-weight="700">M</text>`,
      stepper: `<circle cx="22" cy="13" r="9" ${line}/><circle cx="22" cy="13" r="4" ${muted}/><path d="M22 4v-3m9 12h3m-12 9v3m-9-12H4" ${muted}/>`,
      joystick: `<circle cx="22" cy="13" r="9" ${line}/><circle cx="22" cy="13" r="3" fill="${sub}"/>`,
      encoder: `<circle cx="22" cy="13" r="9" ${line}/><path d="M22 13l5-6" stroke="#ef4444" stroke-width="2"/>`,
      seg7: `<path d="M13 5h17l-2 3H15zM12 12h17l-2 3H14zM11 19h17l-2 3H13z" fill="#ef4444" opacity=".8"/>`,
      seg4: `<rect x="6" y="5" width="7" height="17" rx="1" ${line}/><rect x="17" y="5" width="7" height="17" rx="1" ${line}/><rect x="28" y="5" width="7" height="17" rx="1" ${line}/>`,
      max7219: `<rect x="7" y="4" width="31" height="19" rx="3" ${line}/><text x="22" y="17" text-anchor="middle" fill="#ef4444" font-size="10" font-weight="700">8.8</text>`,
      stepper: `<circle cx="22" cy="13" r="9" ${line}/><path d="M22 13l0-7" stroke="#ef4444" stroke-width="2"/>`
    };
    return shell + (symbols[type] || `<rect x="5" y="4" width="35" height="19" rx="4" ${line}/><path d="M10 10h25m-25 7h25" ${muted}/>`);
  }

  function renderSVG(units) {
    const rowHeights = units.map((u) => Math.max(100, 100 + Math.max(0, u.terms.length - 1) * 25));
    const total = rowHeights.reduce((a,b) => a+b, 0) + Math.max(0, units.length - 1) * 24;
    const height = Math.max(470, total + 110);
    const boardTop = 34, boardBottom = height - 25;
    const wires = [];
    const cards = [];
    let cardY = 44;

    units.forEach((unit, index) => {
      const h = rowHeights[index];
      const terminalYs = unit.terms.map((t, i) => cardY + 83 + i * 25);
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
      const glyph = componentGlyph(unit.type, ink, sub);
      cards.push(`<g transform="translate(570 ${cardY})"><rect x="0" y="0" width="310" height="${h}" rx="12" fill="${fill}" stroke="${unit.inferred ? '#64748b' : '#3b82f6'}" stroke-width="1.7"/><text x="14" y="23" fill="${ink}" font-size="13" font-weight="700">${esc(unit.title)}</text><g transform="translate(258 5)">${glyph}</g><g transform="translate(13 39)">${terminalText}</g>${unit.inferred ? `<text x="296" y="23" text-anchor="end" fill="${sub}" font-size="9">CODE</text>` : ''}</g>`);
      cardY += h + 24;
    });

    const digitalPins = DIGITAL.map((p, i) => `<g><circle cx="34" cy="${102+i*17}" r="4" fill="${pinColor(p)}"/><text x="48" y="${106+i*17}" fill="#e2e8f0" font-size="10">D${p}</text></g>`).join('');
    const analogPins = ANALOG.map((p, i) => `<g><circle cx="300" cy="${103+i*29}" r="4" fill="${pinColor(p)}"/><text x="287" y="${107+i*29}" text-anchor="end" fill="#e2e8f0" font-size="10">${p}</text></g>`).join('');
    const powerPins = `<g><circle cx="300" cy="${height-68}" r="4" fill="#ef4444"/><text x="287" y="${height-64}" text-anchor="end" fill="#e2e8f0" font-size="10">5V</text><circle cx="300" cy="${height-38}" r="4" fill="#94a3b8"/><text x="287" y="${height-34}" text-anchor="end" fill="#e2e8f0" font-size="10">GND</text></g>`;
    const board = `<g><rect x="20" y="${boardTop}" width="300" height="${boardBottom-boardTop}" rx="16" fill="#163c35" stroke="#4b8f79" stroke-width="2"/><rect x="75" y="${boardTop+22}" width="190" height="${boardBottom-boardTop-44}" rx="10" fill="#1f2937" stroke="#64748b"/><text x="170" y="${boardTop+48}" text-anchor="middle" fill="#f8fafc" font-size="17" font-weight="700">ARDUINO</text><text x="170" y="${boardTop+70}" text-anchor="middle" fill="#94a3b8" font-size="12">UNO R3</text><rect x="120" y="${boardTop+95}" width="100" height="65" rx="5" fill="#0b1220" stroke="#64748b"/><text x="170" y="${boardTop+132}" text-anchor="middle" fill="#cbd5e1" font-size="11">ATmega328P</text><text x="34" y="${boardTop+86}" fill="#cbd5e1" font-size="9">NUMÉRIQUE</text><text x="287" y="${boardTop+86}" text-anchor="end" fill="#cbd5e1" font-size="9">ANALOGIQUE</text>${digitalPins}${analogPins}${powerPins}<text x="170" y="${boardBottom-10}" text-anchor="middle" fill="#cbd5e1" font-size="10">DESSIN FONCTIONNEL · NON À L'ÉCHELLE</text></g>`;
    const bg = currentStyle === 'electric' ? '#fbfaf5' : '#e3ebf6';
    const grid = currentStyle === 'electric' ? '#e5e1d3' : '#d3deec';
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 ${height}" role="img" aria-label="Schéma Arduino UNO généré depuis les blocs"><defs><pattern id="uno-schem-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="${grid}" stroke-width="1"/></pattern></defs><rect width="920" height="${height}" fill="${bg}"/><rect width="920" height="${height}" fill="url(#uno-schem-grid)"/>${board}${wires.join('')}${cards.join('')}</svg>`;
  }

  function stagedKey(ui, ti) { return `${ui}:${ti}`; }

  function applyStagedToUnits(units) {
    units.forEach((unit, ui) => unit.terms.forEach((term, ti) => {
      const key = stagedKey(ui, ti);
      if (stagedPins.has(key)) term.pin = stagedPins.get(key);
    }));
    return units;
  }

  function renderEditors(units) {
    const options = [
      '<option value="">— Non affectée —</option>',
      ...ALL_PINS.map((pin) => `<option value="${esc(pin)}">${esc(displayPin(pin))}</option>`)
    ].join('');

    if (!units.length) {
      return '<div class="v38-schem-empty-side">Aucun composant à régler. Ajoute des blocs de capteurs, d’entrées ou de sorties dans l’organigramme.</div>';
    }

    return units.map((unit, ui) => `
      <section class="uno-schematic-unit v38-schem-unit">
        <header>
          <b>${esc(unit.title)}</b>
          <span>${unit.inferred ? 'CODE' : esc(unit.kind)}</span>
        </header>
        <div class="uno-schematic-term-grid">
          ${unit.terms.map((term, ti) => `
            <label>
              <span>${esc(term.label)}</span>
              ${term.role === 'sig' && term.key && !term.fixed && unit.node
                ? `<select data-unit="${ui}" data-term="${ti}">${options}</select>`
                : `<output>${esc(term.role === 'vcc' ? '+5 V' : term.role === 'gnd' ? 'GND' : displayPin(term.pin))}</output>`}
            </label>
          `).join('')}
        </div>
      </section>
    `).join('');
  }

  function projectName() {
    return $('#project-name')?.value?.trim() || 'Mon projet';
  }

  function updateHint(diag, units) {
    const hint = $('#uno-schem-hint', rootEl);
    if (!hint) return;
    const missing = diag.problems.filter((p) => p.type === 'warn').length;
    const conflicts = diag.problems.filter((p) => p.type === 'error').length;
    const state = isDirty ? 'Modifications en attente : clique sur « Appliquer au projet » pour mettre à jour les blocs et le code.'
      : conflicts ? `${conflicts} conflit(s) de broche détecté(s). Vérifie les affectations avant le téléversement.`
      : missing ? `${missing} borne(s) de signal non affectée(s).`
      : 'Schéma généré à partir des blocs et du code Arduino du projet.';
    hint.textContent = `${units.length} composant(s) détecté(s). ${state}`;
    hint.dataset.state = isDirty || diag.problems.length ? 'warning' : 'ok';
  }

  function render() {
    if (!rootEl) return;

    currentUnits = applyStagedToUnits(collectUnits());
    const diag = diagnostics(currentUnits);

    const diagram = $('#uno-schematic-diagram', rootEl);
    const editors = $('#uno-schematic-editors', rootEl);
    const problems = $('#uno-schematic-diagnostics', rootEl);

    diagram.innerHTML = currentUnits.length
      ? renderSVG(currentUnits)
      : '<div class="uno-schematic-empty"><strong>Aucun composant électronique détecté</strong><span>Ajoute des blocs (LED, capteurs, écran…) ou du code utilisant digitalWrite, analogRead, etc.</span></div>';

    editors.innerHTML = renderEditors(currentUnits);

    for (const select of rootEl.querySelectorAll('select[data-unit]')) {
      const unit = currentUnits[Number(select.dataset.unit)];
      const term = unit?.terms[Number(select.dataset.term)];
      select.value = term?.pin || '';
    }

    if (!diag.problems.length) {
      problems.innerHTML = '<div class="uno-schematic-ok">✓ Aucun conflit détecté parmi les broches connues.</div>';
    } else {
      problems.innerHTML = `
        <div class="uno-schematic-problems">
          <b>${diag.problems.length} point(s) à vérifier</b>
          ${diag.problems.map((problem) => `
            <div class="${problem.type}">${problem.type === 'error' ? '⚠' : '•'} ${esc(problem.text)}</div>
          `).join('')}
        </div>`;
    }

    const componentCount = $('#uno-schem-count', rootEl);
    const status = $('#uno-schem-simulation-status', rootEl);
    const applyButton = $('[data-apply]', rootEl);
    if (componentCount) componentCount.textContent = String(currentUnits.length);
    if (status) status.textContent = isDirty ? 'Modifications en attente' : (diag.problems.length ? 'Vérifications nécessaires' : 'Schéma prêt');
    if (applyButton) applyButton.disabled = !isDirty;
    updateHint(diag, currentUnits);
  }

  function setStyle(style) {
    currentStyle = style;
    const state = studio();
    const value = style === 'electric' ? 'Électricien' : 'Visuel';
    if (state?.S?.prefs) {
      state.S.prefs.schema_style = value;
      try {
        const prefs = JSON.parse(localStorage.getItem('uno.prefs') || '{}');
        prefs.schema_style = value;
        localStorage.setItem('uno.prefs', JSON.stringify(prefs));
      } catch (_) {}
    }
    const button = $('[data-style]', rootEl);
    if (button) button.textContent = style === 'electric' ? '◐  Électricien ▸' : '◐  Visuel ▸';
    render();
  }

  function regenerate() {
    if (isDirty && !confirm('Tes modifications de broches non appliquées seront perdues. Régénérer le schéma depuis le projet ?')) return;
    stagedPins.clear();
    isDirty = false;
    try { studio()?.generate?.(); } catch (_) {}
    render();
  }

  function applyToProject() {
    if (!isDirty) return;
    const state = studio();
    const applied = [];

    for (const [key, value] of stagedPins.entries()) {
      const [uiText, tiText] = key.split(':');
      const unit = currentUnits[Number(uiText)];
      const term = unit?.terms[Number(tiText)];
      if (!unit?.node || !term?.key || term.fixed) continue;
      if (!unit.node.p || typeof unit.node.p !== 'object') unit.node.p = {};
      unit.node.p[term.key] = value;
      if (!applied.includes(unit.node)) applied.push(unit.node);
    }

    try {
      for (const node of applied) state.editor.refreshNode(node);
      if (typeof state.editor._changed === 'function') state.editor._changed();
      else state.generate?.();
      stagedPins.clear();
      isDirty = false;
      state.generate?.();
      state.S.dirty = true;
      state.editor.updateWires?.();
      render();
      const hint = $('#uno-schem-hint', rootEl);
      if (hint) hint.textContent = '✓ Modifications appliquées aux blocs. Le code Arduino a été régénéré.';
    } catch (error) {
      console.error('Application des broches impossible :', error);
      alert('Impossible d’appliquer les modifications au projet : ' + (error.message || error));
    }
  }

  function fitDiagram() {
    const viewport = $('#uno-schematic-diagram', rootEl);
    if (!viewport) return;
    viewport.scrollTo({ left: 0, top: 0, behavior: 'smooth' });
    const svg = $('svg', viewport);
    if (svg) {
      svg.style.width = '100%';
      svg.style.height = 'auto';
    }
  }

  function exportPNG() {
    const svg = $('#uno-schematic-diagram svg', rootEl);
    if (!svg) { alert('Aucun schéma à exporter.'); return; }
    const markup = new XMLSerializer().serializeToString(svg);
    const blob = new Blob([markup], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const image = new Image();
    image.onload = () => {
      const viewBox = (svg.getAttribute('viewBox') || '0 0 920 600').split(/\s+/).map(Number);
      const width = Math.max(920, viewBox[2] || 920);
      const height = Math.max(470, viewBox[3] || 600);
      const canvas = document.createElement('canvas');
      canvas.width = width * 2;
      canvas.height = height * 2;
      const context = canvas.getContext('2d');
      context.scale(2, 2);
      context.drawImage(image, 0, 0, width, height);
      canvas.toBlob((png) => {
        if (!png) { alert('Impossible de créer le PNG.'); URL.revokeObjectURL(url); return; }
        const pngUrl = URL.createObjectURL(png);
        const a = document.createElement('a');
        a.href = pngUrl;
        a.download = 'UNO-Studio-schema-electronique.png';
        a.click();
        setTimeout(() => URL.revokeObjectURL(pngUrl), 1500);
        URL.revokeObjectURL(url);
      }, 'image/png');
    };
    image.onerror = () => { URL.revokeObjectURL(url); alert('Le schéma ne peut pas être converti en PNG dans ce navigateur.'); };
    image.src = url;
  }

  function open() {
    if (!studio()?.editor) {
      alert('L’éditeur UNO Studio n’est pas encore initialisé. Recharge la page puis réessaie.');
      return;
    }

    close();
    stagedPins.clear();
    isDirty = false;

    const savedStyle = String(studio()?.S?.prefs?.schema_style || 'Électricien').toLowerCase();
    currentStyle = savedStyle.startsWith('él') || savedStyle.startsWith('elec') ? 'electric' : 'visual';
    currentUnits = collectUnits();

    rootEl = document.createElement('div');
    rootEl.className = 'uno-feature-overlay uno-schematic-overlay';
    rootEl.innerHTML = `
      <section class="uno-feature-dialog uno-schematic-dialog v38-schematic-dialog" role="dialog" aria-modal="true" aria-label="Schéma électronique">
        <header class="v38-schematic-heading">
          <div class="v38-schematic-heading-icon">${root.UnoIcons?.svg('bolt', { size: 20 }) || '⚡'}</div>
          <div class="v38-schematic-heading-copy">
            <h2>Schéma électronique — ${esc(projectName())}</h2>
            <p>Génération depuis les blocs et le code Arduino · Arduino UNO</p>
          </div>
          <button type="button" class="v38-feature-close" data-close aria-label="Fermer" title="Fermer">×</button>
        </header>
        <div class="uno-schematic-toolbar v38-schematic-toolbar">
          <button type="button" data-style class="v38-schem-style">${currentStyle === 'electric' ? '◐  Visuel ▸' : '◐  Électricien ▸'}</button>
          <button type="button" data-refresh>↻ Régénérer</button>
          <button type="button" data-apply disabled>✓ Appliquer au projet</button>
          <button type="button" data-fit>⤢ Ajuster</button>
          <button type="button" data-export-png>Exporter PNG…</button>
          <button type="button" data-ai>✦ Analyser avec l’IA</button>
          <span class="v38-schem-toolbar-spacer"></span>
          <label class="v38-schem-speed" title="Réglage réservé au simulateur, pas encore disponible dans le navigateur">Vitesse <select id="uno-schem-speed" disabled><option value="1">×1</option><option value="2">×2</option><option value="5">×5</option><option value="10">×10</option><option value="50">×50</option></select></label>
          <button type="button" class="primary" data-sim disabled title="Le simulateur C++ V38 n’est pas encore porté dans le navigateur">▶ Simuler le programme</button>
        </div>
        <div class="v38-schem-hint" id="uno-schem-hint"></div>
        <div class="uno-schematic-body v38-schematic-body">
          <div class="uno-schematic-diagram v38-schematic-diagram" id="uno-schematic-diagram" aria-label="Schéma électrique généré"></div>
          <aside class="uno-schematic-side v38-schematic-side">
            <section class="v38-schem-sim-card">
              <div class="v38-schem-section-title"><h3>Simulation</h3><span id="uno-schem-simulation-status" class="v38-schem-status">Schéma prêt</span></div>
              <div class="v38-schem-sim-summary"><div><strong id="uno-schem-count">0</strong><span>Composants</span></div><div><strong>UNO</strong><span>Carte cible</span></div></div>
              <p>Le moteur de simulation C++ de la version Windows n’est pas encore disponible dans le navigateur. Les contrôles de broches et les diagnostics du schéma restent utilisables.</p>
            </section>
            <section class="v38-schem-side-section">
              <div class="v38-schem-section-title"><h3>Diagnostics</h3><span>Connexions</span></div>
              <div class="uno-schematic-diagnostics" id="uno-schematic-diagnostics"></div>
            </section>
            <section class="v38-schem-side-section v38-schem-pin-section">
              <div class="v38-schem-section-title"><h3>Affectation des broches</h3><span>Arduino UNO</span></div>
              <div id="uno-schematic-editors"></div>
            </section>
            <section class="v38-schem-serial-card">
              <h3>Moniteur série simulé</h3>
              <pre>La simulation n’est pas démarrée.
Le moniteur série simulé sera disponible après le portage du moteur C++ dans la version Web.</pre>
            </section>
          </aside>
        </div>
        <footer class="v38-schematic-foot"><span>Les changements de broches sont d’abord préparés ici. Clique sur « Appliquer au projet » pour modifier les blocs et régénérer le code.</span><span class="v38-schem-foot-tag">UNO Studio Web</span></footer>
      </section>`;

    document.body.appendChild(rootEl);
    render();

    rootEl.addEventListener('click', onClick);
    rootEl.addEventListener('change', onChange);
    rootEl.addEventListener('click', (event) => { if (event.target === rootEl) close(); });
    rootEl.querySelector('[data-close]').addEventListener('click', close);
    rootEl.querySelector('#uno-schem-speed').addEventListener('change', (event) => { simSpeed = event.target.value; });
    document.addEventListener('keydown', escClose);
  }

  function onClick(event) {
    const action = event.target.closest('[data-style],[data-refresh],[data-apply],[data-fit],[data-export-png],[data-sim],[data-ai]');
    if (!action) return;

    if (action.hasAttribute('data-style')) {
      setStyle(currentStyle === 'electric' ? 'visual' : 'electric');
      return;
    }

    if (action.hasAttribute('data-refresh')) { regenerate(); return; }
    if (action.hasAttribute('data-apply')) { applyToProject(); return; }
    if (action.hasAttribute('data-fit')) { fitDiagram(); return; }
    if (action.hasAttribute('data-export-png')) { exportPNG(); return; }

    if (action.hasAttribute('data-sim')) {
      alert('Le simulateur C++ V38 est disponible dans la version Windows. Son portage dans le navigateur reste à réaliser.');
      return;
    }

    if (action.hasAttribute('data-ai')) {
      if (!root.UnoAI) { alert('Le module Assistant IA n’est pas disponible.'); return; }
      const description = contextDescription(currentUnits, diagnostics(currentUnits));
      root.UnoAI.openPanel();
      root.UnoAI.ask('Analyse ce schéma Arduino : vérifie les conflits de broches, les alimentations, les connexions manquantes et les précautions de câblage. Ne modifie pas automatiquement le projet.', description).catch((error) => console.warn(error));
    }
  }

  function onChange(event) {
    const select = event.target.closest('select[data-unit][data-term]');
    if (select) {
      const ui = Number(select.dataset.unit);
      const ti = Number(select.dataset.term);
      const unit = currentUnits[ui];
      const term = unit?.terms[ti];
      if (!unit?.node || !term?.key || term.fixed) return;
      stagedPins.set(stagedKey(ui, ti), canonicalPin(select.value));
      isDirty = true;
      render();
      return;
    }
  }

  function escClose(event) {
    if (event.key === 'Escape') close();
  }

  function close() {
    if (rootEl) rootEl.remove();
    rootEl = null;
    stagedPins.clear();
    isDirty = false;
    document.removeEventListener('keydown', escClose);
  }

  root.UnoSchematic = {
    open,
    close,
    refresh: render,
    getUnits: () => applyStagedToUnits(collectUnits()).map((u) => ({ kind: u.kind, title: u.title, terminals: u.terms.map((t) => ({ label: t.label, role: t.role, pin: t.pin })) })),
    getDescription: () => { const units = applyStagedToUnits(collectUnits()); return contextDescription(units, diagnostics(units)); }
  };
})(window);
