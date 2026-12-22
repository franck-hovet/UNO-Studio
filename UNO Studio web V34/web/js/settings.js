/* UNO Studio Web — fenêtre « Paramètres » (reproduit SettingsDialog de V34 : recherche, 11 rubriques,
 * interrupteurs, boutons ⓘ, Réinitialiser cette catégorie / Fermer / Appliquer / Confirmer). */
(function (root) {
  'use strict';
  const IC = () => root.UnoIcons, SPEC = () => root.UNO_SPEC;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const DEFAULTS = { mode: 'Sombre', accent: '#2563eb', open_last_project: false, confirm_delete: true, autosave: true, autosave_seconds: 30, start_fullscreen: false,
    show_grid: true, repeat_frames_always: false, schema_style: 'Électricien', voice_input: true, read_responses: true, auto_read: false, voice_speed: '1,00×', mic: '', auto_send: true,
    ai_self_modify: false, ai_retry_timer: true, compiler: 'Automatique', shortcuts: {} };
  const PAGES = [['Assistant IA', 'bot'], ['Général', 'home'], ['Raccourcis clavier', 'sliders'], ['Apparence', 'palette'], ['Éditeur', 'puzzle'], ['Arduino', 'wrench'], ['Voix', 'mic'], ['Données et stockage', 'folder'], ['Comprendre les options', 'help'], ['À propos', 'info'], ['Développeur', 'wrench']];
  const KEYS = { 0: ['ai_self_modify', 'ai_retry_timer'], 1: ['open_last_project', 'confirm_delete', 'autosave', 'autosave_seconds', 'start_fullscreen'], 2: ['shortcuts'], 3: ['mode', 'accent'], 4: ['show_grid', 'repeat_frames_always', 'schema_style'], 6: ['voice_input', 'read_responses', 'auto_read', 'voice_speed', 'mic', 'auto_send'], 5: ['compiler'] };

  function open(api) {
    const { S, modal, info, ask, status, missing, LS, SC, combo } = api; const P = JSON.parse(JSON.stringify(Object.assign({}, DEFAULTS, S.prefs))); P.shortcuts = P.shortcuts || {};
    let cur = 0, query = '';
    const INFO = SPEC().info;
    const infoBtn = (k) => `<button class="infob" data-info="${esc(k)}" title="En savoir plus">${IC().svg('info', { size: 15 })}</button>`;
    const sw = (k) => `<label class="switch"><input type="checkbox" data-p="${k}" ${P[k] ? 'checked' : ''}><i></i></label>`;
    const row = (label, ctrl, infoKey) => `<div class="srow" data-s="${esc(label.toLowerCase())}"><span>${esc(label)}</span><div class="ctl">${infoKey ? infoBtn(infoKey) : ''}${ctrl}</div></div>`;
    const btn = (id, label, icon) => `<button data-act="${id}">${icon ? IC().svg(icon, { size: 15 }) : ''}<span>${esc(label)}</span></button>`;
    const sel = (k, opts) => `<select data-p="${k}">${opts.map((o) => `<option ${String(P[k]) === String(o) ? 'selected' : ''}>${esc(o)}</option>`).join('')}</select>`;
    const sizeOf = (k) => { try { const v = localStorage.getItem('uno.' + k); return v ? new Blob([v]).size : 0; } catch (e) { return 0; } };
    const fmt = (n) => (n < 1024 ? n + ' o' : (n / 1024).toFixed(1) + ' Ko');
    const pages = [
      () => row('Profils IA', btn('ai-open', 'Ouvrir les paramètres de l’Assistant IA', 'bot'), 'Profils IA') + `<div class="muted">L’assistant peut analyser le projet, expliquer les blocs et aider à corriger le code. Il peut aussi proposer des modifications des blocs (ajout, suppression, déplacement, liaison et paramètres). Chaque proposition est affichée et doit être validée avant application. Les clés API restent enregistrées uniquement dans ce navigateur.</div>` + row('Proposer de réessayer quand le minuteur d’une IA se termine', sw('ai_retry_timer'), 'Minuteur d’erreur IA'),
      () => row('Ouvrir le dernier projet au démarrage', sw('open_last_project'), 'Ouvrir le dernier projet') + row('Demander confirmation avant une suppression', sw('confirm_delete'), 'Confirmation de suppression') + row('Enregistrement automatique du projet', sw('autosave'), 'Enregistrement automatique') + row('Fréquence de l’enregistrement automatique', sel('autosave_seconds', [15, 30, 60, 120, 300]).replace(/<option([^>]*)>(\d+)</g, (m, a, n) => `<option value="${n}"${a}>${n < 60 ? n + ' secondes' : n == 60 ? '1 minute' : n / 60 + ' minutes'}<`)) + `<div class="muted">Les réglages sont enregistrés localement dans ce navigateur.</div>` + row('Démarrer en plein écran', sw('start_fullscreen'), 'Plein écran au démarrage'),
      () => `<div class="muted">Cliquez dans une case puis tapez la combinaison voulue. Une case vide = aucun raccourci. « ↻ » rétablit la touche d’origine.</div><div class="sctable">` + SC().map(([id, label, def]) => `<div class="srow" data-s="${esc(label.toLowerCase())}"><span>${esc(label)}</span><div class="ctl"><input class="sck" data-sc="${id}" value="${esc(id in P.shortcuts ? P.shortcuts[id] : def)}" readonly><button class="sqb" data-scr="${id}" title="Rétablir : ${esc(def)}">${IC().svg('refresh', { size: 15 })}</button><button class="sqb" data-scc="${id}" title="Aucun raccourci">${IC().svg('x', { size: 15 })}</button></div></div>`).join('') + `</div><button data-act="sc-all" style="width:100%">Rétablir tous les raccourcis d’origine</button>`,
      () => row('Mode d’affichage', sel('mode', ['Sombre', 'Clair', 'Système']), 'Mode d’affichage') + row('Couleur d’accent', `<label class="colorbtn"><span>${esc(P.accent)}</span><input type="color" data-p="accent" value="${P.accent}"></label>`, 'Couleur d’accent') + `<div class="muted">Le thème est appliqué immédiatement. Certaines fenêtres déjà ouvertes peuvent nécessiter un rechargement.</div><button data-act="reset-colors" style="width:100%">${IC().svg('refresh', { size: 15 })}<span>Réinitialiser les couleurs</span></button>`,
      () => row('Afficher la grille de l’organigramme', sw('show_grid'), 'Grille') + row('Toujours afficher le cadre des blocs répétés', sw('repeat_frames_always'), 'Cadre des blocs répétés') + row('Vue', btn('recenter', 'Recentrer l’organigramme'), 'Recentrer l’organigramme') + row('Style du schéma électronique par défaut', sel('schema_style', ['Électricien', 'Visuel']), 'Schéma électronique'),
      () => row('Ports série', btn('c-serial', 'Actualiser les ports', 'refresh'), 'Ports Arduino') + row('Outil de compilation', btn('c-cli', 'Vérifier Arduino CLI', 'search'), 'Arduino CLI') + row('Compilation', btn('c-cli', 'Compiler', 'gear'), 'Compiler') + row('Téléversement', btn('c-cli', 'Téléverser', 'upload'), 'Téléverser') + `<div class="muted">Cette rubrique regroupe les outils liés à la carte Arduino, aux ports, aux bibliothèques et au téléversement.</div>` + row('Moniteur série — mesures', btn('c-serial', 'Ouvrir le dossier des mesures CSV', 'folder_open'), 'Mesures CSV') + row('Moniteur série — capteurs', btn('forget-sensors', 'Oublier noms et couleurs', 'refresh'), 'Capteurs mémorisés') + row('Compilateur Arduino', `<select data-p="compiler"><option>Automatique</option></select><button data-act="c-cli">Parcourir…</button><button data-act="c-cli">Tester</button>`, 'Choix du compilateur') + `<div class="muted">Le choix est utilisé par « Compiler » et « Téléverser ». Vous pouvez laisser « Automatique » pour le comportement habituel.</div><div class="note">Ces outils exigent le connecteur Arduino CLI / matériel USB (dossier connecteurs-exterieurs/). Ils ne sont pas simulés.</div>`,
      () => row('Utiliser l’entrée vocale', sw('voice_input'), 'Entrée vocale') + row('Autoriser la lecture des réponses', sw('read_responses'), 'Lecture vocale') + row('Lire automatiquement les réponses', sw('auto_read'), 'Lecture automatique') + row('Vitesse de lecture', sel('voice_speed', ['0,75×', '1,00×', '1,25×', '1,50×', '1,75×', '2,00×']), 'Vitesse de lecture') + row('Microphone utilisé', `<select data-p="mic" id="mic-sel"><option value="">Microphone par défaut du système</option></select>`) + row('Envoyer automatiquement après la dictée', sw('auto_send'), 'Envoi automatique') + `<div class="two">${btn('mic-test', 'Tester le microphone', 'mic')}${btn('voice-test', 'Tester la voix', 'volume')}</div>`,
      () => { const items = [['projects', 'Projets enregistrés', 'Enregistrés dans ce navigateur'], ['programHistory', 'Historique des programmes', 'Entrées ajoutées à chaque enregistrement'], ['custom', 'Blocs personnalisés', 'Vos blocs'], ['errors', 'Journal d’erreurs', 'Utile uniquement pour diagnostiquer un problème']]; const tot = items.reduce((a, i) => a + sizeOf(i[0]), 0) + sizeOf('prefs');
        return row('Données locales', btn('export', 'Exporter les données locales', 'download'), 'Données locales') + `<div class="muted">Les clés API ne sont jamais conservées dans cette version web et ne sont jamais ajoutées au code Arduino généré.</div><div class="h2">Espace occupé sur ce navigateur</div><div class="muted">Voici tout ce que UNO Studio conserve sur cet ordinateur. Cochez ce que vous jugez inutile puis cliquez sur « Supprimer la sélection » : rien n’est supprimé sans votre confirmation.</div><div class="h3">Espace utilisé : ${fmt(tot)}</div><table class="tbl"><tr><th></th><th>Élément</th><th>Détail</th><th>Taille</th></tr>${items.map((i) => `<tr><td><input type="checkbox" data-del="${i[0]}"></td><td>${i[1]}</td><td>${i[2]}</td><td>${fmt(sizeOf(i[0]))}</td></tr>`).join('')}<tr><td></td><td>Paramètres</td><td>Données essentielles : non supprimables ici</td><td>${fmt(sizeOf('prefs'))}</td></tr></table><button data-act="del-sel">Supprimer la sélection</button>`; },
      () => `<div class="para">Niveau d’assistance : quantité de détails demandés à l’IA.\n\nContexte transmis : informations du projet envoyées à l’IA.\n\nAide au diagnostic : utilise davantage de contexte utile pour rechercher la cause d’un problème.\n\nEntrée vocale : transforme votre voix en texte.\n\nLecture vocale : lit les réponses à voix haute.\n\nLecture automatique : lance cette lecture automatiquement.</div>`,
      () => `<div>UNO Studio V34</div><div>Environnement de programmation visuelle Arduino avec assistant IA intégré.</div><div class="muted">Version Web : conversion HTML / CSS / JavaScript de V34_main.py. Le générateur de code est vérifié identique au Python d’origine sur 664 scénarios.</div>`,
      () => row('Outils avancés', btn('dev-tools', 'Ouvrir les outils développeur', 'wrench'), 'Mode développeur') + row('Historique des pannes', btn('errlog', 'Journal des erreurs', 'wrench'), 'Journal des erreurs')
    ];
    let bodyEl;
    const render = () => {
      const nav = bodyEl.querySelector('.nav-list'), pg = bodyEl.querySelector('.page'); const q = query.trim().toLowerCase();
      nav.innerHTML = PAGES.map((p, i) => `<div class="${i === cur ? 'on' : ''}" data-i="${i}">${IC().svg(p[1], { size: 16 })}<span>${esc(p[0])}</span></div>`).join('');
      pg.innerHTML = `<h3>${IC().svg(PAGES[cur][1], { size: 17 })}<span>${esc(PAGES[cur][0])}</span></h3>` + pages[cur]();
      if (q) pg.querySelectorAll('.srow').forEach((r) => { r.style.display = r.getAttribute('data-s').includes(q) ? '' : 'none'; });
      if (cur === 6) fillMics();
    };
    async function fillMics() { try { const dev = (await navigator.mediaDevices.enumerateDevices()).filter((d) => d.kind === 'audioinput' && d.label); const s = bodyEl.querySelector('#mic-sel'); dev.forEach((d) => { const o = document.createElement('option'); o.value = d.deviceId; o.textContent = d.label; if (d.deviceId === P.mic) o.selected = true; s.appendChild(o); }); } catch (e) { /* ignoré */ } }
    const errs = () => LS.get('errors', []);
    const actions = {
      'ai-open': () => root.UnoAI ? root.UnoAI.openSettings() : missing({ label: 'Assistant IA', doc: 'web/js/ai.js' }), 'c-serial': () => root.UnoConnectors.require('serial', missing), 'c-cli': () => root.UnoConnectors.require('arduinoCli', missing),
      'reset-colors': () => { P.accent = DEFAULTS.accent; render(); },
      'recenter': () => { api.editor.fitAll(); status('Vue recentrée.'); },
      'sc-all': () => { P.shortcuts = {}; render(); },
      'forget-sensors': () => { localStorage.removeItem('uno.sensors'); status('Noms et couleurs des capteurs oubliés.'); },
      'export': () => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.startsWith('uno.')) o[k] = localStorage.getItem(k); } const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(o, null, 1)], { type: 'application/json' })); a.download = 'uno-studio-donnees.json'; a.click(); },
      'del-sel': async () => { const ks = [...bodyEl.querySelectorAll('[data-del]:checked')].map((c) => c.getAttribute('data-del')); if (!ks.length) return; if (await ask('Supprimer la sélection', 'Supprimer définitivement : ' + ks.join(', ') + ' ?')) { ks.forEach((k) => localStorage.removeItem('uno.' + k)); if (ks.includes('programHistory')) S.programHistory = []; if (ks.includes('custom')) { S.custom = []; api.populate(); } render(); } },
      'dev-tools': () => info('Outils développeur', 'La modification des blocs intégrés (DeveloperDialog de V34) n’est pas encore convertie : voir « Restant à convertir » dans le README.'),
      'errlog': () => info('Journal des erreurs', errs().length ? errs().slice(-30).join('\n') : 'Aucune erreur enregistrée.'),
      'voice-test': () => { if (!('speechSynthesis' in root)) { info('Tester la voix', 'La synthèse vocale n’est pas disponible dans ce navigateur.'); return; } const u = new SpeechSynthesisUtterance('Bonjour, ceci est un test de la voix de UNO Studio.'); u.lang = 'fr-FR'; u.rate = parseFloat(String(P.voice_speed).replace(',', '.')) || 1; speechSynthesis.cancel(); speechSynthesis.speak(u); },
      'mic-test': async () => { try { const st = await navigator.mediaDevices.getUserMedia({ audio: P.mic ? { deviceId: P.mic } : true }); st.getTracks().forEach((t) => t.stop()); info('Tester le microphone', 'Le microphone fonctionne : l’accès a été accordé.'); fillMics(); } catch (e) { info('Tester le microphone', 'Impossible d’accéder au microphone : ' + (e.message || e.name)); } }
    };
    return modal('', (b, dlg) => {
      dlg.querySelector('h3').remove(); dlg.classList.add('settingsdlg'); bodyEl = b; b.style.flex = '1';
      b.innerHTML = `<div class="stitle">${IC().svg('gear', { size: 19 })}<span>PARAMÈTRES DE UNO STUDIO</span><button class="settings-nav-toggle" type="button" aria-controls="settings-nav-list" aria-expanded="false">Rubriques</button></div><input class="ssearch" placeholder="Rechercher un paramètre…" spellcheck="false"><div class="settings"><div class="nav-list" id="settings-nav-list"></div><div class="page"></div></div>`;
      b.addEventListener('click', (e) => {
        const toggle = e.target.closest('.settings-nav-toggle');
        if (toggle) {
          const open = !dlg.classList.contains('settings-nav-open');
          dlg.classList.toggle('settings-nav-open', open);
          toggle.setAttribute('aria-expanded', String(open));
          return;
        }
        const t = e.target.closest('button, [data-i]'); if (!t) {
          if (dlg.classList.contains('settings-nav-open') && !e.target.closest('.nav-list')) {
            dlg.classList.remove('settings-nav-open');
            const navButton = dlg.querySelector('.settings-nav-toggle'); if (navButton) navButton.setAttribute('aria-expanded', 'false');
          }
          return;
        }
        const i = t.getAttribute('data-i'); if (i !== null) {
          cur = Number(i);
          dlg.classList.remove('settings-nav-open');
          const navButton = dlg.querySelector('.settings-nav-toggle'); if (navButton) navButton.setAttribute('aria-expanded', 'false');
          render(); return;
        }
        const ik = t.getAttribute('data-info'); if (ik) { info(ik, INFO[ik] || ''); return; }
        const r = t.getAttribute('data-scr'), c = t.getAttribute('data-scc'); if (r) { delete P.shortcuts[r]; render(); return; } if (c) { P.shortcuts[c] = ''; render(); return; }
        const a = t.getAttribute('data-act'); if (a && actions[a]) actions[a]();
      });
      b.addEventListener('keydown', (e) => { const sc = e.target.getAttribute && e.target.getAttribute('data-sc'); if (sc) { e.preventDefault(); e.stopPropagation(); const c = combo(e); if (c === 'Backspace' || c === 'Delete') P.shortcuts[sc] = ''; else if (c) P.shortcuts[sc] = c; e.target.value = P.shortcuts[sc]; } });
      b.addEventListener('input', (e) => { if (e.target.classList.contains('ssearch')) { query = e.target.value; render(); } });
      b.addEventListener('change', (e) => { const k = e.target.getAttribute('data-p'); if (!k) return; let v = e.target.type === 'checkbox' ? e.target.checked : e.target.value; if (k === 'autosave_seconds') v = Number(v); P[k] = v; if (k === 'accent') { render(); } });
      render(); return {};
    }, [{ label: 'Réinitialiser cette catégorie', cls: 'left-btn', get: () => { (KEYS[cur] || []).forEach((k) => { P[k] = JSON.parse(JSON.stringify(DEFAULTS[k])); }); if (cur === 2) P.shortcuts = {}; render(); return false; } },
      { label: 'Fermer', value: null }, { label: 'Appliquer', get: () => { commit(false); return false; } }, { label: 'Confirmer', cls: 'primary', get: () => commit(true) }], { width: 'min(1100px,96vw)' });
    function commit(close) {
      const seen = {}, dup = []; for (const [id, label, def] of SC()) { const s = id in P.shortcuts ? P.shortcuts[id] : def; if (s) { if (seen[s]) dup.push(`${s} : « ${seen[s]} » et « ${label} »`); seen[s] = label; } }
      if (dup.length) { info('Raccourcis en conflit', 'Une même combinaison est utilisée deux fois :\n\n' + dup.join('\n') + '\n\nModifiez-en une avant d’enregistrer.'); return false; }
      for (const [id, , def] of SC()) if (P.shortcuts[id] === def) delete P.shortcuts[id];
      S.prefs = JSON.parse(JSON.stringify(P)); LS.set('prefs', S.prefs); api.applyPrefs(); status('Paramètres enregistrés.'); return close ? true : false;
    }
  }
  root.UnoSettings = { open, DEFAULTS };
})(window);
