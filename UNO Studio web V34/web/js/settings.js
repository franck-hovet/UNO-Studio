/* UNO Studio Web — Paramètres V38.
 * Mise en page et rubriques calquées sur SettingsDialog de V38_main.py.
 * Les préférences sont conservées dans le stockage local du navigateur.
 */
(function (root) {
  'use strict';

  const IC = () => root.UnoIcons;
  const SPEC = () => root.UNO_SPEC;
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  const DEFAULTS = {
    mode: 'Sombre', accent: '#2563eb',
    open_last_project: false, confirm_delete: true,
    autosave: true, autosave_seconds: 30,
    show_grid: true, repeat_frames_always: false,
    schema_style: 'Électricien',
    voice_input: true, read_responses: true, auto_read: false,
    voice_speed: '1,00×', mic: '', auto_send: true,
    ai_self_modify: false, ai_retry_timer: true,
    compiler: 'Automatique', shortcuts: {}
  };

  const PAGES = [
    ['Général', 'home', 'démarrage projet confirmations enregistrement automatique'],
    ['Apparence', 'palette', 'clair sombre système thème couleur accent'],
    ['Éditeur', 'puzzle', 'organigramme grille zoom blocs cadre répétition'],
    ['Assistant IA', 'bot', 'profils modèles clés api contexte comportement'],
    ['Voix', 'mic', 'microphone lecture vitesse reconnaissance dictée'],
    ['Données et stockage', 'folder', 'projets historique stockage local export suppression'],
    ['Arduino', 'wrench', 'ports série compiler téléverser arduino cli'],
    ['Développeur', 'code', 'outils avancés journal erreurs diagnostics'],
    ['Comprendre les options', 'help', 'aide explications niveaux contexte'],
    ['À propos', 'info', 'version UNO Studio informations']
  ];

  const KEYS = {
    0: ['open_last_project', 'confirm_delete', 'autosave', 'autosave_seconds'],
    1: ['mode', 'accent'],
    2: ['show_grid', 'repeat_frames_always', 'schema_style'],
    3: ['ai_self_modify', 'ai_retry_timer'],
    4: ['voice_input', 'read_responses', 'auto_read', 'voice_speed', 'mic', 'auto_send'],
    6: ['compiler']
  };

  function open(api) {
    const { S, modal, info, ask, status, missing, LS, SC, combo } = api;
    const P = JSON.parse(JSON.stringify(Object.assign({}, DEFAULTS, S.prefs || {})));
    P.shortcuts = P.shortcuts || {};
    let cur = 0;
    let searchQuery = '';
    let bodyEl = null;
    const infoMap = SPEC()?.info || {};
    const icon = (name, size = 16) => IC()?.svg(name, { size }) || '';

    const infoBtn = (key) => `<button type="button" class="v38-info" data-info="${esc(key)}" title="En savoir plus" aria-label="Informations">${icon('info', 15)}</button>`;
    const switchControl = (key) => `<label class="switch v38-switch"><input type="checkbox" data-pref="${key}" ${P[key] ? 'checked' : ''}><i></i></label>`;
    const button = (action, label, iconName = '') => `<button type="button" class="v38-action" data-action="${action}">${iconName ? icon(iconName, 15) : ''}<span>${esc(label)}</span></button>`;
    const select = (key, values, labels = values) => `<select data-pref="${key}">${values.map((v, i) => `<option value="${esc(v)}" ${String(P[key]) === String(v) ? 'selected' : ''}>${esc(labels[i])}</option>`).join('')}</select>`;
    const row = (label, control, key = '', description = '') => `
      <div class="v38-setting-row" data-search="${esc((label + ' ' + description).toLowerCase())}">
        <div class="v38-setting-copy"><span>${esc(label)}</span>${description ? `<small>${esc(description)}</small>` : ''}</div>
        <div class="v38-setting-controls">${key ? infoBtn(key) : ''}${control}</div>
      </div>`;
    const section = (title, description = '') => `<div class="v38-settings-section"><h4>${esc(title)}</h4>${description ? `<p>${esc(description)}</p>` : ''}</div>`;

    const storageSize = (key) => {
      try {
        const value = localStorage.getItem('uno.' + key);
        return value ? new Blob([value]).size : 0;
      } catch (_) { return 0; }
    };
    const formatSize = (n) => n < 1024 ? `${n} o` : n < 1048576 ? `${(n / 1024).toFixed(1)} Ko` : `${(n / 1048576).toFixed(2)} Mo`;

    const pageContent = [
      () => section('Démarrage', 'Comportement de UNO Studio lorsque tu ouvres l’application.') +
        row('Ouvrir le dernier projet au démarrage', switchControl('open_last_project'), 'Ouvrir le dernier projet', 'Recharge le dernier projet local disponible.') +
        row('Demander confirmation avant une suppression', switchControl('confirm_delete'), 'Confirmation de suppression', 'Évite les suppressions accidentelles.') +
        section('Enregistrement automatique', 'Cette sauvegarde locale est indépendante de la sauvegarde dans ton compte Google.') +
        row('Enregistrement automatique du projet', switchControl('autosave'), 'Enregistrement automatique', 'Enregistre régulièrement le projet sur cet appareil.') +
        row('Fréquence de l’enregistrement automatique', select('autosave_seconds', [15, 30, 60, 120, 300], ['15 secondes', '30 secondes', '1 minute', '2 minutes', '5 minutes'])) +
        `<div class="v38-settings-note">Les préférences de cette page sont enregistrées localement dans ce navigateur.</div>`,

      () => section('Apparence', 'Personnalise l’apparence de l’éditeur.') +
        row('Mode d’affichage', select('mode', ['Sombre', 'Clair', 'Système']), 'Mode d’affichage', 'Système suit le thème de ton appareil lorsque le navigateur le permet.') +
        row('Couleur d’accent', `<label class="v38-color-control"><input type="color" data-pref="accent" value="${esc(P.accent)}"><span>${esc(P.accent)}</span></label>`, 'Couleur d’accent', 'Couleur utilisée pour les actions principales et les sélections.') +
        `<div class="v38-settings-note">Le thème est prévisualisé immédiatement. Clique sur Enregistrer pour conserver le réglage.</div>` +
        button('reset-colors', 'Réinitialiser les couleurs', 'refresh'),

      () => section('Organigramme', 'Réglages de l’espace de programmation visuelle.') +
        row('Afficher la grille de l’organigramme', switchControl('show_grid'), 'Grille', 'Affiche ou masque la grille derrière les blocs.') +
        row('Toujours afficher le cadre des blocs répétés', switchControl('repeat_frames_always'), 'Cadre des blocs répétés', 'Garde visible le cadre transparent des blocs contenus dans une boucle RÉPÉTER.') +
        row('Style du schéma électronique par défaut', select('schema_style', ['Électricien', 'Visuel']), 'Style du schéma', 'Choisit le style utilisé lors de la prochaine ouverture du générateur.') +
        row('Vue de l’organigramme', button('recenter', 'Recentrer l’organigramme', 'fit'), 'Recentrer l’organigramme', 'Replace la vue pour montrer tous les blocs du projet.'),

      () => section('Profils IA', 'Chaque profil possède sa clé API, son modèle, son historique et ses options.') +
        row('Profils IA', button('ai-open', 'Ouvrir les paramètres de l’Assistant IA', 'bot'), 'Profils IA', 'Configure OpenAI, Gemini, Claude, Mistral ou un fournisseur compatible OpenAI.') +
        row('Proposer de réessayer après un délai d’erreur', switchControl('ai_retry_timer'), 'Minuteur d’erreur IA', 'Affiche une possibilité de nouvelle tentative lorsque le fournisseur impose une attente.') +
        `<div class="v38-settings-note">Les clés API IA restent enregistrées dans ce navigateur. Elles ne sont pas envoyées à Firebase et ne sont jamais intégrées au code Arduino généré.</div>`,

      () => section('Reconnaissance vocale', 'Réglages des entrées vocales dans le navigateur.') +
        row('Utiliser l’entrée vocale', switchControl('voice_input'), 'Entrée vocale', 'Autorise l’utilisation du microphone lorsque le navigateur le prend en charge.') +
        row('Autoriser la lecture des réponses', switchControl('read_responses'), 'Lecture vocale', 'Autorise la lecture à voix haute des réponses de l’assistant.') +
        row('Lire automatiquement les réponses', switchControl('auto_read'), 'Lecture automatique', 'Lit automatiquement les réponses lorsqu’elles sont terminées.') +
        row('Vitesse de lecture', select('voice_speed', ['0,75×', '1,00×', '1,25×', '1,50×', '1,75×', '2,00×'])) +
        row('Microphone utilisé', `<select data-pref="mic" id="v38-mic-select"><option value="">Microphone par défaut du système</option></select>`) +
        row('Envoyer automatiquement après la dictée', switchControl('auto_send'), 'Envoi automatique', 'Envoie le texte reconnu sans clic supplémentaire.') +
        `<div class="v38-settings-button-row">${button('mic-test', 'Tester le microphone', 'mic')}${button('voice-test', 'Tester la voix', 'volume')}</div>`,

      () => {
        const items = [
          ['projects', 'Projets locaux', 'Projets enregistrés dans ce navigateur'],
          ['programHistory', 'Historique des programmes', 'Entrées de l’historique local'],
          ['custom', 'Blocs personnalisés', 'Blocs créés par toi'],
          ['errors', 'Journal des erreurs', 'Informations utiles au diagnostic']
        ];
        const total = items.reduce((sum, item) => sum + storageSize(item[0]), 0) + storageSize('prefs');
        return section('Stockage local', 'Ces données restent sur cet appareil et ne sont pas automatiquement partagées avec le compte Google.') +
          row('Données locales', button('export', 'Exporter les données locales', 'download'), 'Données locales') +
          `<div class="v38-storage-summary"><span>Espace occupé sur ce navigateur</span><strong>${formatSize(total)}</strong></div>` +
          `<div class="v38-settings-note">Les projets du compte Google sont stockés séparément dans Firebase Cloud Firestore. Utilise la page « Projets » pour les consulter et les gérer.</div>` +
          `<div class="v38-storage-table"><div class="v38-storage-head"><span></span><span>Élément</span><span>Détail</span><span>Taille</span></div>` +
          items.map((item) => `<label class="v38-storage-row"><input type="checkbox" data-delete-local="${item[0]}"><b>${esc(item[1])}</b><span>${esc(item[2])}</span><small>${formatSize(storageSize(item[0]))}</small></label>`).join('') +
          `<div class="v38-storage-row fixed"><span></span><b>Paramètres</b><span>Données essentielles</span><small>${formatSize(storageSize('prefs'))}</small></div></div>` +
          button('delete-local', 'Supprimer la sélection', 'trash');
      },

      () => section('Outils Arduino', 'Les fonctions matérielles nécessitent les connecteurs extérieurs adaptés au navigateur.') +
        row('Ports série', button('serial', 'Actualiser les ports', 'refresh'), 'Ports Arduino', 'Actualise les ports lorsque le connecteur matériel est disponible.') +
        row('Outil de compilation', button('arduino', 'Vérifier Arduino CLI', 'search'), 'Arduino CLI', 'La compilation locale nécessite un connecteur ou un outil installé sur la machine.') +
        row('Moniteur série — mesures', button('serial', 'Ouvrir le connecteur série', 'monitor_pulse'), 'Moniteur série') +
        row('Compilateur Arduino', `<select data-pref="compiler"><option>Automatique</option></select>`, 'Choix du compilateur') +
        `<div class="v38-settings-note warning">GitHub Pages ne peut pas lancer directement Arduino CLI ni accéder librement aux ports USB. Ces fonctions nécessitent un connecteur local.</div>`,

      () => section('Outils avancés', 'Informations de diagnostic de la version Web.') +
        row('Outils développeur', button('dev-tools', 'Ouvrir les outils développeur', 'wrench'), 'Mode développeur') +
        row('Historique des pannes', button('errlog', 'Afficher le journal des erreurs', 'file'), 'Journal des erreurs') +
        `<div class="v38-settings-note">Les erreurs techniques du navigateur peuvent également être consultées avec F12 → Console.</div>`,

      () => `<div class="v38-help-block"><h4>Niveau d’assistance</h4><p>Le niveau Essentiel donne une réponse courte. Standard fournit une aide pratique. Avancé et Expert Arduino ajoutent davantage de détails techniques.</p><h4>Contexte transmis à l’IA</h4><p>Tu peux choisir dans les paramètres de l’Assistant IA si le modèle reçoit le bloc sélectionné, l’organigramme, le code Arduino, les bibliothèques et les informations de la carte.</p><h4>Clés API</h4><p>Les clés API sont enregistrées localement dans le navigateur. Ne les partage jamais et ne les intègre pas dans les projets exportés.</p><h4>Stockage</h4><p>Les projets locaux restent sur l’appareil. Les projets du compte Google sont enregistrés dans Firebase Cloud Firestore et peuvent être retrouvés depuis un autre appareil après connexion au même compte.</p><h4>Connecteurs</h4><p>La compilation, le téléversement, les ports USB et certaines fonctions matérielles nécessitent un connecteur extérieur.</p></div>`,

      () => `<div class="v38-about-card"><div class="v38-about-logo">UNO</div><h3>UNO Studio Web</h3><p>Environnement de programmation visuelle pour Arduino.</p><div class="v38-about-version">Version Web V38 · Interface navigateur</div><p class="muted">La version Web partage le catalogue et le format des projets avec la version ordinateur. Certaines fonctions Windows spécifiques doivent être adaptées au navigateur.</p></div>`
    ];

    const render = () => {
      if (!bodyEl) return;
      const nav = bodyEl.querySelector('.v38-settings-nav');
      const content = bodyEl.querySelector('.v38-settings-content');
      const q = searchQuery.trim().toLowerCase();
      nav.innerHTML = PAGES.map((page, index) => {
        const matches = !q || page.join(' ').toLowerCase().includes(q) || (pageContent[index]().replace(/<[^>]+>/g, ' ').toLowerCase().includes(q));
        return `<button type="button" class="v38-settings-nav-item ${index === cur ? 'active' : ''}" data-page="${index}" ${matches ? '' : 'hidden'}>${icon(page[1], 17)}<span>${esc(page[0])}</span></button>`;
      }).join('');

      const active = PAGES[cur];
      content.innerHTML = `<div class="v38-settings-page-title"><div><h3>${icon(active[1], 18)}${esc(active[0])}</h3><p>${esc(active[2])}</p></div><button type="button" class="v38-settings-nav-toggle" data-nav-toggle>Rubriques</button></div><div class="v38-settings-page-body">${pageContent[cur]()}</div>`;

      if (q) {
        content.querySelectorAll('[data-search]').forEach((el) => {
          el.hidden = !el.dataset.search.includes(q);
        });
        if (!content.querySelector('[data-search]:not([hidden])')) {
          const note = document.createElement('p');
          note.className = 'v38-no-search-result';
          note.textContent = 'Aucun réglage correspondant dans cette rubrique.';
          content.querySelector('.v38-settings-page-body').appendChild(note);
        }
      }

      if (cur === 4) fillMicrophones();
      if (q) {
        const firstMatch = PAGES.findIndex((p, index) => (p.join(' ').toLowerCase().includes(q) || pageContent[index]().replace(/<[^>]+>/g, ' ').toLowerCase().includes(q)));
        if (firstMatch >= 0 && firstMatch !== cur && !content.querySelector('[data-search]:not([hidden])')) {
          // La recherche ne change pas la page de manière récursive : le clic dans la navigation choisit la rubrique.
        }
      }
    };

    async function fillMicrophones() {
      const selectEl = bodyEl?.querySelector('#v38-mic-select');
      if (!selectEl || !navigator.mediaDevices?.enumerateDevices) return;
      try {
        const devices = (await navigator.mediaDevices.enumerateDevices()).filter((d) => d.kind === 'audioinput');
        const previous = P.mic || '';
        selectEl.innerHTML = '<option value="">Microphone par défaut du système</option>';
        devices.forEach((device, index) => {
          const option = document.createElement('option');
          option.value = device.deviceId;
          option.textContent = device.label || `Microphone ${index + 1}`;
          selectEl.appendChild(option);
        });
        selectEl.value = previous;
      } catch (_) { /* autorisation facultative */ }
    }

    const actions = {
      'ai-open': () => root.UnoAI ? root.UnoAI.openSettings() : missing({ label: 'Assistant IA', doc: 'web/js/ai.js' }),
      'reset-colors': () => { P.accent = DEFAULTS.accent; previewTheme(); render(); },
      'recenter': () => { api.editor.fitAll(); status('Vue recentrée.'); },
      'serial': () => root.UnoConnectors?.require('serial', missing),
      'arduino': () => root.UnoConnectors?.require('arduinoCli', missing),
      'export': () => {
        const out = {};
        for (let i = 0; i < localStorage.length; i++) {
          const key = localStorage.key(i);
          if (key && key.startsWith('uno.')) out[key] = localStorage.getItem(key);
        }
        const url = URL.createObjectURL(new Blob([JSON.stringify(out, null, 2)], { type: 'application/json' }));
        const a = document.createElement('a'); a.href = url; a.download = 'uno-studio-donnees-locales.json'; a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1200);
      },
      'delete-local': async () => {
        const keys = [...bodyEl.querySelectorAll('[data-delete-local]:checked')].map((el) => el.dataset.deleteLocal);
        if (!keys.length) { info('Stockage local', 'Sélectionne au moins un élément à supprimer.'); return; }
        const accepted = await ask('Supprimer la sélection', `Supprimer les données locales suivantes : ${keys.join(', ')} ? Cette opération ne supprime pas les projets du compte Google.`);
        if (!accepted) return;
        keys.forEach((key) => localStorage.removeItem('uno.' + key));
        if (keys.includes('programHistory')) S.programHistory = [];
        if (keys.includes('custom')) { S.custom = []; api.populate(); }
        status('Données locales sélectionnées supprimées.'); render();
      },
      'dev-tools': () => info('Outils développeur', 'Les outils développeur avancés de la version Windows ne sont pas encore entièrement convertis dans le navigateur.'),
      'errlog': () => {
        let errors = [];
        try { errors = JSON.parse(localStorage.getItem('uno.errors') || '[]'); } catch (_) {}
        info('Journal des erreurs', errors.length ? errors.slice(-30).join('\n') : 'Aucune erreur enregistrée.');
      },
      'voice-test': () => {
        if (!('speechSynthesis' in root)) { info('Test de la voix', 'La synthèse vocale n’est pas disponible dans ce navigateur.'); return; }
        const utterance = new SpeechSynthesisUtterance('Bonjour, ceci est un test de la voix de UNO Studio.');
        utterance.lang = 'fr-FR';
        utterance.rate = Math.max(.5, Math.min(2, parseFloat(String(P.voice_speed).replace(',', '.')) || 1));
        speechSynthesis.cancel(); speechSynthesis.speak(utterance);
      },
      'mic-test': async () => {
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: P.mic ? { deviceId: { exact: P.mic } } : true });
          stream.getTracks().forEach((track) => track.stop());
          info('Test du microphone', 'Le microphone fonctionne et l’accès a été accordé.');
          fillMicrophones();
        } catch (error) {
          info('Test du microphone', `Impossible d’accéder au microphone : ${error.message || error.name}`);
        }
      }
    };

    return modal('', (b, dlg) => {
      dlg.classList.add('settingsdlg', 'v38-settings-dialog');
      const titleBar = dlg.querySelector('.dlg-titlebar');
      if (titleBar) titleBar.remove();
      bodyEl = b;
      b.classList.add('v38-settings-modal-body');
      b.innerHTML = `
        <div class="v38-settings-shell">
          <div class="v38-settings-heading"><div class="v38-settings-heading-icon">${icon('gear', 21)}</div><div><h2>PARAMÈTRES DE UNO STUDIO</h2><p>Personnalise ton environnement de programmation.</p></div><button type="button" class="v38-settings-mobile-close" data-close-x aria-label="Fermer">×</button></div>
          <label class="v38-settings-search"><span>${icon('search', 16)}</span><input class="v38-settings-search-input" placeholder="Rechercher un paramètre…" spellcheck="false"></label>
          <div class="v38-settings-layout"><nav class="v38-settings-nav" aria-label="Rubriques des paramètres"></nav><main class="v38-settings-content"></main></div>
        </div>`;

      b.querySelector('.v38-settings-search-input').addEventListener('input', (event) => {
        searchQuery = event.target.value.trim().toLowerCase();
        if (searchQuery) {
          const first = PAGES.findIndex((page, index) => page.join(' ').toLowerCase().includes(searchQuery) || pageContent[index]().replace(/<[^>]+>/g, ' ').toLowerCase().includes(searchQuery));
          if (first >= 0) cur = first;
        }
        render();
      });

      b.addEventListener('click', async (event) => {
        const closeX = event.target.closest('[data-close-x]');
        if (closeX) { dlg.querySelector('.btns button:nth-last-child(2)')?.click(); return; }
        const navToggle = event.target.closest('[data-nav-toggle]');
        if (navToggle) { dlg.classList.toggle('v38-settings-nav-open'); return; }
        const pageButton = event.target.closest('[data-page]');
        if (pageButton) { cur = Number(pageButton.dataset.page); dlg.classList.remove('v38-settings-nav-open'); render(); return; }
        const infoButton = event.target.closest('[data-info]');
        if (infoButton) { info(infoButton.dataset.info, infoMap[infoButton.dataset.info] || ''); return; }
        const actionButton = event.target.closest('[data-action]');
        if (actionButton && actions[actionButton.dataset.action]) {
          await actions[actionButton.dataset.action]();
        }
      });

      b.addEventListener('change', (event) => {
        const key = event.target.dataset.pref;
        if (!key) return;
        let value = event.target.type === 'checkbox' ? event.target.checked : event.target.value;
        if (key === 'autosave_seconds') value = Number(value);
        P[key] = value;
        if (key === 'mode' || key === 'accent') previewTheme();
        if (key === 'accent') {
          const label = event.target.closest('.v38-color-control')?.querySelector('span');
          if (label) label.textContent = value;
        }
      });

      render();
      return {};
    }, [
      { label: '↺ Réinitialiser cette catégorie', cls: 'left-btn', get: () => { resetCurrent(); return false; } },
      { label: 'Fermer', value: null },
      { label: 'Enregistrer', cls: 'primary', get: () => save() }
    ], { width: 'min(1080px, 96vw)' });

    function previewTheme() {
      const old = S.prefs;
      S.prefs = Object.assign({}, old, { mode: P.mode, accent: P.accent });
      api.applyPrefs();
      S.prefs = old;
    }

    function save() {
      S.prefs = JSON.parse(JSON.stringify(P));
      LS.set('prefs', S.prefs);
      api.applyPrefs();
      status('Paramètres enregistrés.');
      return true;
    }

    function resetCurrent() {
      (KEYS[cur] || []).forEach((key) => {
        P[key] = JSON.parse(JSON.stringify(DEFAULTS[key]));
      });
      if (cur === 1) previewTheme();
      render();
    }
  }

  root.UnoSettings = { open, DEFAULTS };
})(window);
