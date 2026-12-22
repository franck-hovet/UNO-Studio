/* UNO Studio Web — générateur de code Arduino.
 * Port fidèle de Main.generate / Main.seq / _v25_hoist / helpers de V33_main.py.
 * Entrée : un « graphe » {nodes, wires, repeatGroups, selected, integrated}
 *   node  = {uid, kind, title, cat, p:{}, code, x, y}
 *   wire  = {from:node, branch:'out'|'oui'|'non', to:node}
 *   repeatGroups : Map(node -> Set(node)) ; selected : Set(node)
 */
(function (root) {
  'use strict';
  const APP = 'UNO Studio V34';

  const B = () => root.UNO_BLOCKS;
  function normalizedParams(kind, params) {
    const base = Object.assign({}, (B().DEFAULTS[kind] || {}));
    for (const [key, value] of Object.entries(params || {})) {
      if (kind in B().DEFAULTS && (value === null || value === undefined || String(value).trim() === '') && key in base) continue;
      base[key] = value;
    }
    return base;
  }
  const nodeHeight = (kind) => (kind === 'if_else' ? 118 : 88);

  const g = (p, k, d) => (Object.prototype.hasOwnProperty.call(p, k) ? p[k] : d);
  const san = (s) => String(s).replace(/[^A-Za-z0-9_]/g, '_');
  // Équivalent de la mise en forme Python « :g »
  function fmtG(x) {
    if (!isFinite(x)) return String(x);
    if (x === 0) return '0';
    let s = Number(x).toPrecision(6);
    if (s.indexOf('e') >= 0) {
      let [m, e] = s.split('e');
      if (m.indexOf('.') >= 0) m = m.replace(/0+$/, '').replace(/\.$/, '');
      const sign = e[0] === '-' ? '-' : '+'; let digits = e.replace(/^[+-]/, ''); if (digits.length < 2) digits = '0' + digits;
      return m + 'e' + sign + digits;
    }
    if (s.indexOf('.') >= 0) s = s.replace(/0+$/, '').replace(/\.$/, '');
    return s;
  }
  // json.dumps(..., ensure_ascii=True) de Python
  function jsonAscii(s) {
    let out = JSON.stringify(s);
    out = out.replace(/[\u007f-\uffff]/g, (c) => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0'));
    return out;
  }
  const jsonUtf8 = (s) => JSON.stringify(s);
  // str.splitlines() de Python
  const splitlines = (s) => { s = String(s); if (!s) return []; const parts = s.split(/\r\n|[\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029]/); if (parts[parts.length - 1] === '') parts.pop(); return parts; };

  const LCD_MAP = {
    'à':'a','â':'a','ä':'a','á':'a','ã':'a','å':'a','æ':'ae','ç':'c','é':'e','è':'e','ê':'e','ë':'e','í':'i','ì':'i','î':'i','ï':'i',
    'ñ':'n','ó':'o','ò':'o','ô':'o','ö':'o','õ':'o','œ':'oe','ú':'u','ù':'u','û':'u','ü':'u','ý':'y','ÿ':'y',
    'À':'A','Â':'A','Ä':'A','Á':'A','Ã':'A','Å':'A','Æ':'AE','Ç':'C','É':'E','È':'E','Ê':'E','Ë':'E','Í':'I','Ì':'I','Î':'I','Ï':'I',
    'Ñ':'N','Ó':'O','Ò':'O','Ô':'O','Ö':'O','Õ':'O','Œ':'OE','Ú':'U','Ù':'U','Û':'U','Ü':'U','Ý':'Y'
  };
  function lcdSafe(raw) {
    let out = '';
    for (const ch of Array.from(String(raw))) {
      if (ch in LCD_MAP) out += LCD_MAP[ch]; else out += ch;
    }
    let ascii = '';
    for (const ch of Array.from(out)) ascii += (ch.codePointAt(0) < 128 ? ch : '?');
    return ascii.replace(/\\/g, '/');
  }

  // ---------- helpers C++ globaux ----------
  const DIGITS = 'const byte d[10]={0b00111111,0b00000110,0b01011011,0b01001111,0b01100110,0b01101101,0b01111101,0b00000111,0b01111111,0b01101111};';
  function sevenseg1Helper(n) {
    const p = n.p; const arr = ['a','b','c','d','e','f','g','dp'].map((x) => p[x]).join(',');
    return `void afficher7seg1_${n.uid}(int v) { v=((v%10)+10)%10; const int s[]={ ${arr} }; ${DIGITS} for(int i=0;i<7;i++) digitalWrite(s[i], (d[v]>>i)&1); }`;
  }
  function sevenseg4Helper(n) {
    const p = n.p; const seg = ['a','b','c','d','e','f','g','dp'].map((x) => p[x]).join(','); const digs = ['d1','d2','d3','d4'].map((x) => p[x]).join(',');
    return `void afficher7seg4_${n.uid}(long num) { const int s[]={ ${seg} }; const int dg[]={ ${digs} }; ${DIGITS} int val[4]={(int)((num/1000)%10),(int)((num/100)%10),(int)((num/10)%10),(int)(num%10)}; for(int pos=0;pos<4;pos++){ for(int z=0;z<4;z++) digitalWrite(dg[z], LOW); for(int i=0;i<7;i++) digitalWrite(s[i], (d[val[pos]]>>i)&1); digitalWrite(dg[pos], HIGH); delay(2); } }`;
  }
  function stepperHelper(n) {
    const p = n.p; const pins = ['in1','in2','in3','in4'].map((x) => p[x]).join(',');
    const SEQ = n.kind === 'uln2003_stepper' ? '{1,1,0,0}, {0,1,1,0}, {0,0,1,1}, {1,0,0,1}' : '{1,0,1,0}, {0,1,1,0}, {0,1,0,1}, {1,0,0,1}';
    return `void stepper4_${n.uid}(long steps, int delai) { const int s[]={ ${pins} }; const byte seq[4][4]={ ${SEQ} }; int dir=steps>=0?1:-1; long count=steps>=0?steps:-steps; for(long i=0;i<count;i++){ int q=(dir>0)?(i%4):(3-(i%4)); for(int j=0;j<4;j++) digitalWrite(s[j],seq[q][j]); delay(max(1,delai)); } for(int j=0;j<4;j++) digitalWrite(s[j],LOW); }`;
  }
  function keypadHelper(n) {
    const p = n.p; const rows = [1,2,3,4].map((i) => p['r' + i]).join(','); const cols = [1,2,3,4].map((i) => p['c' + i]).join(',');
    return `char lireTouche4x4_${n.uid}() { const int r[4]={${rows}}; const int c[4]={${cols}}; const char k[4][4]={{'1','2','3','A'},{'4','5','6','B'},{'7','8','9','C'},{'*','0','#','D'}}; for(int i=0;i<4;i++){ for(int z=0;z<4;z++) digitalWrite(r[z],HIGH); digitalWrite(r[i],LOW); for(int j=0;j<4;j++) if(digitalRead(c[j])==LOW){ delay(20); while(digitalRead(c[j])==LOW){}; return k[i][j]; } } return 0; }`;
  }
  function dhtHelper(n) {
    return `bool lireDHT11_${n.uid}(int pin, int &temperature, int &humidite) { byte data[5]={0,0,0,0,0}; ` +
      'pinMode(pin,OUTPUT); digitalWrite(pin,LOW); delay(20); digitalWrite(pin,HIGH); delayMicroseconds(30); pinMode(pin,INPUT_PULLUP); ' +
      'unsigned long t=micros(); while(digitalRead(pin)==HIGH){ if(micros()-t>200) return false; } ' +
      't=micros(); while(digitalRead(pin)==LOW){ if(micros()-t>200) return false; } ' +
      't=micros(); while(digitalRead(pin)==HIGH){ if(micros()-t>200) return false; } ' +
      'for(int i=0;i<40;i++){ t=micros(); while(digitalRead(pin)==LOW){ if(micros()-t>200) return false; } ' +
      'unsigned long start=micros(); while(digitalRead(pin)==HIGH){ if(micros()-start>200) return false; } ' +
      'data[i/8]<<=1; if(micros()-start>40) data[i/8]|=1; } ' +
      'if((byte)(data[0]+data[1]+data[2]+data[3])!=data[4]) return false; humidite=data[0]; temperature=data[2]; return true; }';
  }


  function lcd595Map(p) {
    return String(p.brochage || 'A').trim().toUpperCase().startsWith('B')
      ? { shift: 0, rs: 0x10, en: 0x20 }
      : { shift: 4, rs: 0x02, en: 0x08 };
  }
  function lcd595Helper(p) {
    const map = lcd595Map(p);
    const ds = g(p, 'ds', '4'), clk = g(p, 'shcp', '5'), latch = g(p, 'stcp', '6');
    return `// LCD1602 piloté par une puce 74HC595, sans bibliothèque\n` +
      `const int LCD595_DS = ${ds}; const int LCD595_CLK = ${clk}; const int LCD595_LATCH = ${latch};\n` +
      `void lcd595_out(byte v) { digitalWrite(LCD595_LATCH, LOW); shiftOut(LCD595_DS, LCD595_CLK, MSBFIRST, v); digitalWrite(LCD595_LATCH, HIGH); }\n` +
      `void lcd595_nibble(byte n, bool rs) { byte b = ((n & 0x0F) << ${map.shift}) | (rs ? 0x${map.rs.toString(16).padStart(2,'0').toUpperCase()} : 0); lcd595_out(b); lcd595_out(b | 0x${map.en.toString(16).padStart(2,'0').toUpperCase()}); delayMicroseconds(2); lcd595_out(b); delayMicroseconds(60); }\n` +
      `void lcd595_send(byte v, bool rs) { lcd595_nibble(v >> 4, rs); lcd595_nibble(v & 0x0F, rs); }\n` +
      `void lcd595_init() { delay(50); lcd595_nibble(0x03, false); delay(5); lcd595_nibble(0x03, false); delay(1); lcd595_nibble(0x03, false); lcd595_nibble(0x02, false); lcd595_send(0x28, false); lcd595_send(0x0C, false); lcd595_send(0x06, false); lcd595_send(0x01, false); delay(2); }\n` +
      `void lcd595_print(byte col, byte row, const char* s) { lcd595_send(0x80 | ((row ? 0x40 : 0x00) + col), false); byte i = col; while (*s && i < 16) { lcd595_send(*s++, true); i++; } while (i < 16) { lcd595_send(' ', true); i++; } }`;
  }

  // ---------- Générateur ----------
  class CodeGenerator {
    constructor(graph) { this.G = graph; }

    nodesSorted(list) { return list.slice().sort((a, b) => (a.y - b.y) || (a.x - b.x)); }
    starts() {
      const targets = new Set(this.G.wires.map((w) => w.to));
      return this.G.nodes.filter((n) => !targets.has(n));
    }
    nextNodes(n, branch) {
      const br = branch === 'oui' ? 'oui' : branch === 'non' ? 'non' : 'out';
      const out = [];
      for (const w of this.G.wires) if (w.from === n && (w.branch || 'out') === br && !out.includes(w.to)) out.push(w.to);
      return this.nodesSorted(out);
    }
    repeatGroupFor(r) {
      const rg = this.G.repeatGroups;
      if (rg && rg.has(r)) return new Set(rg.get(r));
      const sel = this.G.selected || new Set();
      if (!sel.has(r)) return new Set();
      return new Set([...sel].filter((n) => n !== r));
    }
    skip(x) {
      const ctx = this._ctx || [];
      for (const [r, grp] of this._groups) if (!ctx.includes(r) && grp.has(x)) return true;
      return false;
    }
    follow(nodes, seen, ind, allowed) {
      let o = [];
      for (const t of nodes) {
        if (allowed != null && !allowed.has(t)) continue;
        if (this.skip(t)) continue;
        o = o.concat(this.seq(t, seen, ind, allowed));
      }
      return o;
    }

    seq(n, seen, ind, allowed) {
      if (!n) return [];
      seen = new Set(seen || []);
      if (ind === undefined) ind = 1;
      if (seen.has(n)) return ['  '.repeat(ind) + '// Boucle détectée'];
      seen.add(n);
      const p = n.p, k = n.kind, pre = '  '.repeat(ind); let o = [];
      this._visited.add(n);
      const integrated = this.G.integrated || {};

      if (k === 'repeat') {
        let fois;
        try { const v = parseFloat(String(g(p, 'fois', '10')).replace(',', '.')); if (!isFinite(v)) throw 0; fois = Math.max(0, Math.trunc(v)); } catch (e) { fois = 10; }
        const group = this.repeatGroupFor(n);
        if (group.size) {
          o.push(pre + `for (int repetition_${n.uid} = 0; repetition_${n.uid} < ${fois}; repetition_${n.uid}++) {`);
          const starts = [];
          this._ctx.push(n);
          try {
            for (const gn of group) {
              if (this.skip(gn)) continue;
              let incoming = false;
              for (const w of this.G.wires) if (w.to === gn && group.has(w.from)) { incoming = true; break; }
              if (!incoming) starts.push(gn);
            }
            starts.sort((a, b) => (a.y - b.y) || (a.x - b.x));
            const bodySeen = new Set();
            for (const gn of starts) o = o.concat(this.seq(gn, bodySeen, ind + 1, group));
            if (!starts.length) o.push(pre + '  // Groupe vide');
          } finally { this._ctx.pop(); }
          o.push(pre + '}');
          const exits = this.nextNodes(n).filter((x) => !group.has(x));
          for (const w of this.G.wires) {
            if (group.has(w.from) && !group.has(w.to) && w.to !== n && !exits.includes(w.to)) exits.push(w.to);
          }
          exits.sort((a, b) => (a.y - b.y) || (a.x - b.x));
          o = o.concat(this.follow(exits, seen, ind, allowed));
          return o;
        }
        const target = this.nextNodes(n);
        o.push(pre + `for (int repetition_${n.uid} = 0; repetition_${n.uid} < ${fois}; repetition_${n.uid}++) {`);
        if (target.length) o = o.concat(this.follow(target, new Set(seen), ind + 1, allowed));
        else o.push(pre + '  // Aucun bloc à répéter');
        o.push(pre + '}');
        return o;
      }

      const L = (s) => pre + s;
      if (p.__frozen_code) {
        for (const line of splitlines(p.__frozen_code)) o.push(pre + line);
      } else if (integrated[k] && integrated[k].code && !('__frozen_code' in p)) {
        for (const line of splitlines(integrated[k].code)) o.push(pre + line);
      } else if (k === 'button' || k === 'digital_read') o.push(L(`int ${g(p,'nom','valeur')} = digitalRead(${g(p,'broche','2')});`));
      else if (k === 'analog_read') o.push(L(`int ${g(p,'nom','valeur')} = analogRead(${g(p,'broche','A0')});`));
      else if (k === 'membrane_switch') {
        o.push(L(`char touche_${n.uid} = lireTouche4x4_${n.uid}();`)); o.push(L(`if (touche_${n.uid} != 0) Serial.println(touche_${n.uid});`));
      } else if (k === 'joystick') {
        o.push(L(`int ${g(p,'nom_x','joystick_x')} = analogRead(${g(p,'x','A0')});`), L(`int ${g(p,'nom_y','joystick_y')} = analogRead(${g(p,'y','A1')});`), L(`int joystick_bouton_${n.uid} = digitalRead(${g(p,'bouton','2')});`));
      } else if (k === 'rotary_encoder') {
        const nm = g(p, 'nom', 'encodeur');
        o.push(L(`int ${nm}_clk = digitalRead(${g(p,'clk','2')});`), L(`int ${nm}_dt = digitalRead(${g(p,'dt','3')});`), L(`int ${nm}_sw = digitalRead(${g(p,'sw','4')});`));
      } else if (k === 'ir_receiver') {
        o.push(L('if (IrReceiver.decode()) {'), L('  Serial.println(IrReceiver.decodedIRData.decodedRawData, HEX);'), L('  IrReceiver.resume();'), L('}'));
      } else if (k === 'sound_sensor' || k === 'water_sensor' || k === 'photoresistor') {
        o.push(L(`int ${g(p,'nom','valeur')} = analogRead(${g(p,'broche','A0')});`));
      } else if (k === 'pir') o.push(L(`int ${g(p,'nom','mouvement')} = digitalRead(${g(p,'broche','2')});`));
      else if (k === 'dht11') {
        const t = g(p, 'nom_temp', 'temperature'), h = g(p, 'nom_hum', 'humidite');
        o.push(L(`int ${t}_${n.uid} = 0;`), L(`int ${h}_${n.uid} = 0;`),
          L(`if (lireDHT11_${n.uid}(${g(p,'broche','2')}, ${t}_${n.uid}, ${h}_${n.uid})) {`),
          L(`  Serial.print("T="); Serial.print(${t}_${n.uid}); Serial.print(" C H="); Serial.println(${h}_${n.uid});`), L('}'));
      } else if (k === 'thermistor') {
        const rraw = g(p, 'resistance', '10000'); let rfix = (rraw === '' || rraw === null || rraw === undefined) ? 10000 : parseFloat(rraw); if (!isFinite(rfix)) rfix = 10000;
        const nom = g(p, 'nom', 'temperature'), pin = g(p, 'broche', 'A0');
        o.push(L(`int adc_${n.uid} = analogRead(${pin});`), L(`float rntc_${n.uid} = ${fmtG(rfix)} * (1023.0 / max(1, adc_${n.uid}) - 1.0);`),
          L(`float ${nom} = 1.0 / (log(max(1.0, rntc_${n.uid}) / 10000.0) / 3950.0 + 1.0 / 298.15) - 273.15;`));
      } else if (k === 'tilt') o.push(L(`int ${g(p,'nom','inclinaison')} = digitalRead(${g(p,'broche','2')});`));
      else if (k === 'ultrasonic') {
        const nom = san(g(p, 'nom', 'distance'));
        o.push(L(`digitalWrite(${g(p,'trig','7')}, LOW);`), L('delayMicroseconds(2);'), L(`digitalWrite(${g(p,'trig','7')}, HIGH);`), L('delayMicroseconds(10);'), L(`digitalWrite(${g(p,'trig','7')}, LOW);`),
          L(`long duree_${nom}_${n.uid} = pulseIn(${g(p,'echo','6')}, HIGH, 30000);`), L(`float ${nom} = duree_${nom}_${n.uid} * 0.0343 / 2.0;`));
      } else if (k === 'builtin_led') o.push(L(`digitalWrite(LED_BUILTIN, ${g(p,'etat','HIGH')});`));
      else if (k === 'digital_write') o.push(L(`digitalWrite(${g(p,'broche','13')}, ${g(p,'etat','HIGH')});`));
      else if (k === 'pwm') o.push(L(`analogWrite(${g(p,'broche','9')}, ${g(p,'valeur','128')});`));
      else if (k === 'servo' || k === 'servo_sg90') {
        const pin = String(g(p, 'broche', '9')), angle = String(g(p, 'angle', '90')), name = 'servo_' + san(pin);
        o.push(L(`${name}.write(constrain(${angle}, 0, 180));`));
      } else if (k === 'active_buzzer') o.push(L(`digitalWrite(${g(p,'broche','8')}, ${g(p,'etat','HIGH')});`));
      else if (k === 'passive_buzzer') o.push(L(`tone(${g(p,'broche','8')}, ${g(p,'frequence','1000')}, ${g(p,'duree','200')});`));
      else if (k === 'relay') o.push(L(`digitalWrite(${g(p,'broche','7')}, ${g(p,'etat','HIGH')});`));
      else if (k === 'fan_motor') o.push(L(`analogWrite(${g(p,'broche','5')}, constrain(${g(p,'vitesse','200')},0,255));`));
      else if (k === 'rgb_led') {
        o.push(L(`analogWrite(${g(p,'r','9')}, constrain(${g(p,'rouge','0')},0,255));`), L(`analogWrite(${g(p,'g','10')}, constrain(${g(p,'vert','0')},0,255));`), L(`analogWrite(${g(p,'b','11')}, constrain(${g(p,'bleu','255')},0,255));`));
      } else if (k === 'potentiometer') o.push(L(`int ${g(p,'nom','potentiometre')} = analogRead(${g(p,'broche','A0')});`));
      else if (k === 'led') o.push(L(`digitalWrite(${g(p,'broche','13')}, ${g(p,'etat','HIGH')});`));
      else if (k === 'rfid') {
        o.push(L('if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {'), L('  Serial.print("UID: ");'),
          L('  for (byte i = 0; i < rfid.uid.size; i++) { if (rfid.uid.uidByte[i] < 0x10) Serial.print("0"); Serial.print(rfid.uid.uidByte[i], HEX); Serial.print(" "); }'),
          L('  Serial.println();'), L('  rfid.PICC_HaltA();'), L('  rfid.PCD_StopCrypto1();'), L('}'));
      } else if (k === 'rtc_ds1307') {
        o.push(L('Wire.beginTransmission(0x68); Wire.write(0); Wire.endTransmission();'), L('Wire.requestFrom(0x68, 7);'), L('if (Wire.available() >= 7) {'),
          L('  byte ss=Wire.read(), mm=Wire.read(), hh=Wire.read(), dow=Wire.read(), dd=Wire.read(), mo=Wire.read(), yy=Wire.read();'),
          L('  Serial.print("RTC " ); Serial.print(hh, HEX); Serial.print(":"); Serial.print(mm, HEX); Serial.print(":"); Serial.print(ss, HEX); Serial.print("  " ); Serial.print(dd, HEX); Serial.print("/"); Serial.print(mo, HEX); Serial.print("/20"); Serial.println(yy, HEX);'), L('}'));
      } else if (k === 'gy521') {
        o.push(L('Wire.beginTransmission(0x68); Wire.write(0x3B); Wire.endTransmission(false); Wire.requestFrom(0x68, 14, true);'), L('if (Wire.available() >= 14) {'),
          L('  int16_t ax=Wire.read()<<8|Wire.read(), ay=Wire.read()<<8|Wire.read(), az=Wire.read()<<8|Wire.read();'),
          L('  Wire.read(); Wire.read(); Wire.read(); Wire.read(); Wire.read(); Wire.read();'),
          L('  int16_t gx=Wire.read()<<8|Wire.read(), gy=Wire.read()<<8|Wire.read(), gz=Wire.read()<<8|Wire.read();'),
          L('  Serial.print("ACC "); Serial.print(ax); Serial.print(","); Serial.print(ay); Serial.print(","); Serial.println(az);'), L('}'));
      } else if (k === 'lcd1602') {
        const safe = lcdSafe(g(p, 'texte', 'Bonjour !'));
        const text = jsonAscii(safe);
        const col = String(g(p, 'colonne', '0')), ligne = String(g(p, 'ligne', '0')), u = n.uid;
        o.push(L(`static const char* lcd_last_${u} = nullptr;`), L(`const char* lcd_now_${u} = ${text};`),
          L(`if (lcd_last_${u} == nullptr || strcmp(lcd_last_${u}, lcd_now_${u}) != 0) {`),
          L(`  lcd.setCursor(constrain(${col},0,15), constrain(${ligne},0,1));`), L('  lcd.print("                ");'),
          L(`  lcd.setCursor(constrain(${col},0,15), constrain(${ligne},0,1));`), L(`  lcd.print(lcd_now_${u});`), L(`  lcd_last_${u} = lcd_now_${u};`), L('}'));
      } else if (k === 'max7219') o.push(L(`max7219Write_${n.uid}(0x01, constrain(${g(p,'valeur','5')},0,9));`));
      else if (k === 'sevenseg1') o.push(L(`afficher7seg1_${n.uid}(constrain(${g(p,'chiffre','8')},0,9));`));
      else if (k === 'sevenseg4') o.push(L(`afficher7seg4_${n.uid}(${g(p,'nombre','1234')});`));
      else if (k === 'stepper' || k === 'uln2003_stepper') o.push(L(`stepper4_${n.uid}(${g(p,'pas','512')}, ${g(p,'vitesse','8')});`));
      else if (k === 'l293d') {
        const sens = String(g(p, 'sens', 'AVANT')).toUpperCase(); const forward = ['AVANT', 'FORWARD', '1'].includes(sens); const stop = sens === 'STOP';
        if (stop) o.push(L(`digitalWrite(${g(p,'in1','4')}, LOW);`), L(`digitalWrite(${g(p,'in2','5')}, LOW);`), L(`analogWrite(${g(p,'enable','6')}, 0);`));
        else o.push(L(`digitalWrite(${g(p,'in1','4')}, ${forward ? 'HIGH' : 'LOW'});`), L(`digitalWrite(${g(p,'in2','5')}, ${forward ? 'LOW' : 'HIGH'});`), L(`analogWrite(${g(p,'enable','6')}, constrain(${g(p,'vitesse','200')},0,255));`));
      } else if (k === 'serial_write') o.push(L(`Serial.println(${jsonUtf8(String(g(p,'message','Bonjour !')))});`));
      else if (k === 'delay') o.push(L(`delay(${g(p,'millisecondes','500')});`));
      else if (k === 'stop_program') {
        o.push(L('// Fin du programme : la carte reste ici jusqu’au prochain redémarrage.'), L('while (true) { delay(1000); }'));
      } else if (k === 'restart_program') {
        if (String(g(p, 'type', 'Recommencer la boucle')).includes('Redémarrer')) o.push(L('redemarrerCarte();'));
        else o.push(L('return; // Recommence au début de loop().'));
      } else if (k === 'lcd595') {
        const safe = lcdSafe(g(p, 'texte', 'Bonjour !'));
        const text = jsonAscii(safe);
        const col = String(g(p, 'colonne', '0'));
        const ligne = String(g(p, 'ligne', '0'));
        const u = n.uid;
        o.push(
          L(`static const char* lcd595_last_${u} = nullptr;`),
          L(`const char* lcd595_now_${u} = ${text};`),
          L(`if (lcd595_last_${u} == nullptr || strcmp(lcd595_last_${u}, lcd595_now_${u}) != 0) {`),
          L(`  lcd595_print(constrain(${col},0,15), constrain(${ligne},0,1), lcd595_now_${u});`),
          L(`  lcd595_last_${u} = lcd595_now_${u};`),
          L('}')
        );
      }
      else if (k === 'var_create') o.push(L(`int ${g(p,'nom','valeur')} = ${g(p,'valeur','0')};`));
      else if (k === 'var_set') o.push(L(`${g(p,'nom','valeur')} = ${g(p,'valeur','0')};`));
      else if (k === 'var_get') o.push(L(`Serial.println(${g(p,'nom','valeur')});`));
      else if (k === 'and') o.push(L(`bool logique_and_${n.uid} = (${g(p,'gauche','true')}) && (${g(p,'droite','true')});`));
      else if (k === 'or') o.push(L(`bool logique_or_${n.uid} = (${g(p,'gauche','false')}) || (${g(p,'droite','false')});`));
      else if (k === 'not') o.push(L(`bool logique_not_${n.uid} = !(${g(p,'expression','false')});`));
      else if (k === 'compare') o.push(L(`bool comparaison_${n.uid} = (${g(p,'gauche','0')} ${g(p,'operateur','==')} ${g(p,'droite','0')});`));
      else if (k === 'timer') { const tn = san(g(p, 'nom', 'chronometre')); o.push(L(`unsigned long ${tn}_${n.uid} = millis();`)); }
      else if (k === 'serial_read') o.push(L(`String message_recu_${n.uid} = Serial.readStringUntil('\\n');`));
      else if (k === 'serial_clear') o.push(L('while (Serial.available() > 0) Serial.read();'));
      else if (k.startsWith('info_')) o.push(L('// ' + String(g(p, 'description', 'Composant matériel')).replace(/\\n/g, ' ')));
      else if (k === 'custom') { for (const line of splitlines(n.code || '')) o.push(pre + line); }
      else if (k === 'if_else') {
        const cond = String(g(p, 'expression', '') || '').trim() || 'digitalRead(2) == HIGH';
        o.push(pre + `if (${cond}) {`);
        const yes = this.nextNodes(n, 'oui');
        o = o.concat(yes.length ? this.follow(yes, seen, ind + 1, allowed) : [pre + '  // (aucun bloc relié à OUI)']);
        const no = this.nextNodes(n, 'non');
        if (no.length) { o.push(pre + '} else {'); o = o.concat(this.follow(no, seen, ind + 1, allowed)); }
        o.push(pre + '}');
      } else if (k === 'if' || k === 'while') {
        const cond = String(g(p, 'expression', '') || '').trim() || 'digitalRead(2) == HIGH';
        o.push(pre + (k === 'if' ? 'if' : 'while') + ` (${cond}) {`);
        const target = this.nextNodes(n);
        o = o.concat(target.length ? this.follow(target, seen, ind + 1, allowed) : [pre + '  // (aucun bloc à exécuter)']);
        o.push(pre + '}');
        return o;
      } else o.push(pre + 'delay(1);');
      o = o.concat(this.follow(this.nextNodes(n), seen, ind, allowed));
      return o;
    }

    hoist(body) {
      const pat = /^(\s*)(unsigned long|long|int|float|double|bool|byte|char|String)\s+([A-Za-z_]\w*)\s*=\s*(.+);\s*$/;
      const decl = new Map(); const out = [];
      for (let line of body) {
        const m = pat.exec(line);
        if (m) { const [, ind, typ, name, val] = m; if (!decl.has(name)) decl.set(name, typ); line = `${ind}${name} = ${val};`; }
        out.push(line);
      }
      return [out, [...decl].map(([nm, t]) => `${t} ${nm};`)];
    }

    blockLibraries() {
      const libs = []; const kinds = new Set(this.G.nodes.map((n) => n.kind));
      if (kinds.has('servo_sg90') || kinds.has('servo')) libs.push('Servo');
      if (kinds.has('rfid')) libs.push('MFRC522');
      if (kinds.has('ir_receiver')) libs.push('IRremote');
      const integrated = this.G.integrated || {};
      for (const n of this.G.nodes) if (integrated[n.kind] && integrated[n.kind].library) libs.push(integrated[n.kind].library);
      return [...new Set(libs)];
    }

    generate() {
      const nodes = this.G.nodes;
      for (const n of nodes) n.p = normalizedParams(n.kind, n.p);
      let setup = []; const includes = []; const globalsCode = []; const servoPins = [];
      const integrated = this.G.integrated || {};
      for (const n of nodes) {
        const p = n.p, k = n.kind;
        if (k === 'restart_program' && String(g(p, 'type', 'Recommencer la boucle')).includes('Redémarrer') && !globalsCode.some((x) => x.includes('void redemarrerCarte()'))) {
          globalsCode.push('void redemarrerCarte() {\n#if defined(__AVR__)\n  void (*reset)(void) = 0; reset();\n#else\n  NVIC_SystemReset();\n#endif\n}');
        }
        if (['button', 'digital_read', 'rotary_encoder', 'pir', 'tilt'].includes(k)) setup.push(`pinMode(${g(p, 'broche', g(p, 'clk', '2'))}, INPUT);`);
        if (k === 'joystick') setup.push(`pinMode(${g(p,'bouton','2')}, INPUT_PULLUP);`);
        if (['digital_write', 'pwm', 'active_buzzer', 'passive_buzzer', 'relay', 'fan_motor', 'led'].includes(k)) setup.push(`pinMode(${g(p,'broche','13')}, OUTPUT);`);
        if (k === 'builtin_led') setup.push('pinMode(LED_BUILTIN, OUTPUT);');
        if (k === 'rgb_led') setup.push(`pinMode(${g(p,'r','9')}, OUTPUT);`, `pinMode(${g(p,'g','10')}, OUTPUT);`, `pinMode(${g(p,'b','11')}, OUTPUT);`);
        if (k === 'servo_sg90' || k === 'servo') { const pin = String(g(p, 'broche', '9')); if (!servoPins.includes(pin)) servoPins.push(pin); }
        if (k === 'ultrasonic') setup.push(`pinMode(${g(p,'trig','7')}, OUTPUT);`, `pinMode(${g(p,'echo','6')}, INPUT);`);
        if (k === 'rotary_encoder') setup.push(`pinMode(${g(p,'clk','2')}, INPUT_PULLUP);`, `pinMode(${g(p,'dt','3')}, INPUT_PULLUP);`, `pinMode(${g(p,'sw','4')}, INPUT_PULLUP);`);
        if (k === 'ir_receiver') setup.push(`IrReceiver.begin(${g(p,'broche','2')}, ENABLE_LED_FEEDBACK);`);
        if (['serial_write', 'serial_read', 'serial_clear', 'rfid', 'rtc_ds1307', 'gy521', 'dht11', 'var_get'].includes(k)) setup.push('Serial.begin(9600);');
        if (k === 'dht11') { setup.push(`pinMode(${g(p,'broche','2')}, INPUT_PULLUP);`); globalsCode.push(dhtHelper(n)); }
        if (k === 'rfid') setup.push('SPI.begin();', 'rfid.PCD_Init();');
        if (k === 'rtc_ds1307' || k === 'gy521') setup.push('Wire.begin();');
        if (k === 'gy521') setup.push('Wire.beginTransmission(0x68); Wire.write(0x6B); Wire.write(0); Wire.endTransmission(true);');
        if (k === 'max7219') {
          for (const pin of [g(p,'din','11'), g(p,'clk','13'), g(p,'cs','10')]) setup.push(`pinMode(${pin}, OUTPUT);`);
          const cs = g(p,'cs','10'), din = g(p,'din','11'), clk = g(p,'clk','13');
          globalsCode.push(`void max7219Write_${n.uid}(byte reg, byte data) { digitalWrite(${cs}, LOW); shiftOut(${din}, ${clk}, MSBFIRST, reg); shiftOut(${din}, ${clk}, MSBFIRST, data); digitalWrite(${cs}, HIGH); }`);
          setup.push(`max7219Write_${n.uid}(0x09, 0x0F);`, `max7219Write_${n.uid}(0x0A, 0x08);`, `max7219Write_${n.uid}(0x0B, 0x07);`, `max7219Write_${n.uid}(0x0C, 0x01);`);
        }
        if (k === 'sevenseg1') { for (const x of ['a','b','c','d','e','f','g','dp']) setup.push(`pinMode(${p[x]}, OUTPUT);`); globalsCode.push(sevenseg1Helper(n)); }
        if (k === 'sevenseg4') { for (const x of ['a','b','c','d','e','f','g','dp','d1','d2','d3','d4']) setup.push(`pinMode(${p[x]}, OUTPUT);`); globalsCode.push(sevenseg4Helper(n)); }
        if (k === 'stepper' || k === 'uln2003_stepper') { for (const x of ['in1','in2','in3','in4']) setup.push(`pinMode(${p[x]}, OUTPUT);`); globalsCode.push(stepperHelper(n)); }
        if (k === 'l293d') setup.push(`pinMode(${g(p,'in1','4')}, OUTPUT);`, `pinMode(${g(p,'in2','5')}, OUTPUT);`, `pinMode(${g(p,'enable','6')}, OUTPUT);`);
        if (k === 'membrane_switch') {
          const rows = [1,2,3,4].map((i) => p['r' + i]), cols = [1,2,3,4].map((i) => p['c' + i]);
          for (const x of cols) setup.push(`pinMode(${x}, INPUT_PULLUP);`);
          for (const x of rows) setup.push(`pinMode(${x}, OUTPUT); digitalWrite(${x}, HIGH);`);
          globalsCode.push(keypadHelper(n));
        }
      }
      const lcd595Nodes = nodes.filter((n) => n.kind === 'lcd595');
      if (lcd595Nodes.length) {
        const p595 = lcd595Nodes[0].p;
        for (const key of ['ds', 'shcp', 'stcp']) setup.push(`pinMode(${g(p595, key, key === 'ds' ? '4' : key === 'shcp' ? '5' : '6')}, OUTPUT);`);
        setup.push('lcd595_init();');
        globalsCode.push(lcd595Helper(p595));
      }
      const kinds = new Set(nodes.map((n) => n.kind));
      if (kinds.has('lcd1602')) includes.push('#include <LiquidCrystal.h>');
      if (kinds.has('lcd1602') || kinds.has('lcd595')) includes.push('#include <string.h>');
      for (const n of nodes) {
        if (integrated[n.kind] && integrated[n.kind].library) {
          const lib = String(integrated[n.kind].library).trim();
          if (lib) includes.push(`#include <${lib.toLowerCase().endsWith('.h') ? lib : lib + '.h'}>`);
        }
      }
      if (kinds.has('rfid')) includes.push('#include <SPI.h>\n#include <MFRC522.h>');
      if (kinds.has('ir_receiver')) includes.push('#include <IRremote.hpp>');
      if (kinds.has('servo_sg90') || kinds.has('servo')) includes.push('#include <Servo.h>');
      if (kinds.has('rtc_ds1307') || kinds.has('gy521')) includes.push('#include <Wire.h>');
      setup = [...new Set(setup)];
      const servoDecls = servoPins.map((pin) => `Servo servo_${san(pin)};\n`).join('');
      for (const pin of servoPins) setup.push(`servo_${san(pin)}.attach(${pin});`);
      const lcdNodes = nodes.filter((n) => n.kind === 'lcd1602');
      for (const n of nodes) if (n.kind === 'rfid') globalsCode.push(`MFRC522 rfid(${g(n.p,'ss','10')}, ${g(n.p,'rst','9')});`);
      if (lcdNodes.length) {
        const n = lcdNodes[0];
        globalsCode.push(`LiquidCrystal lcd(${g(n.p,'rs','12')}, ${g(n.p,'e','11')}, ${g(n.p,'d4','5')}, ${g(n.p,'d5','4')}, ${g(n.p,'d6','3')}, ${g(n.p,'d7','2')});`);
        setup.push('lcd.begin(16, 2);');
      }
      let body = []; const seen = new Set();
      this._ctx = []; this._visited = new Set(); this._groups = new Map();
      for (const r of nodes) if (r.kind === 'repeat') { const grp = this.repeatGroupFor(r); if (grp.size) this._groups.set(r, grp); }
      const grouped = new Set(); for (const grp of this._groups.values()) for (const x of grp) grouped.add(x);
      for (const n of this.nodesSorted(this.starts())) { if (grouped.has(n)) continue; body = body.concat(this.seq(n, seen)); }
      for (let round = 0; round < nodes.length + 1; round++) {
        const left = this.nodesSorted(nodes).filter((n) => !this._visited.has(n));
        if (!left.length) break;
        const pick = left.find((n) => !grouped.has(n)) || left[0];
        body = body.concat(this.seq(pick, new Set()));
      }
      if (!body.length) body = ['  // Aucun bloc'];
      const [hbody, hoisted] = this.hoist(body); body = hbody;
      if (hoisted.length) globalsCode.push('// Variables\n' + hoisted.join('\n'));
      const includeText = [...new Set(includes)].join('\n');
      const prefix = includeText ? includeText + '\n\n' : '';
      let globalText = [servoDecls].concat(globalsCode).filter((x) => x.trim()).join('\n\n');
      if (globalText) globalText += '\n\n';
      return '// Code généré par ' + APP + '\n\n' + prefix + globalText + 'void setup() {\n' + setup.map((x) => '  ' + x.trim() + '\n').join('') + '}\n\nvoid loop() {\n' + body.join('\n') + '\n}\n';
    }
  }

  root.UnoCodegen = { CodeGenerator, normalizedParams, nodeHeight, APP };
  if (typeof module !== 'undefined') module.exports = root.UnoCodegen;
})(typeof window !== 'undefined' ? window : globalThis);
