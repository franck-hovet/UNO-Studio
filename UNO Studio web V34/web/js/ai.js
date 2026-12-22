/* UNO Studio Web — Assistant IA et profils (conversion du fonctionnement V37).
 * Les clés API restent dans localStorage du navigateur et ne sont jamais envoyées à Firebase.
 */
(function (root) {
  'use strict';

  const STORAGE = 'uno.ai.web.profiles.v1';
  const ACTIVE = 'uno.ai.web.active.v1';
  const CONTEXT = 'uno.ai.web.context.v1.';
  const ASSISTANT_SETTINGS_PREFIX = 'uno.ai.web.assistant-settings.v1.';
  const SESSION_PREFIX = 'uno.ai.web.sessions.v1.';
  const HISTORY_PREFIX = 'uno.ai.web.history.v1.';
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // Fournisseurs et modèles alignés sur AI_BUILTINS / AI_MODEL_PRESETS de V38_main.py.
  const PROVIDERS = {
    openai: {
      label: 'OpenAI', endpoint: 'https://api.openai.com/v1/responses', model: 'gpt-5.6-luna',
      models: ['gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-5.6-luna'],
      help: 'Clé API OpenAI : https://platform.openai.com/api-keys'
    },
    gemini: {
      label: 'Gemini', endpoint: 'https://generativelanguage.googleapis.com/v1beta/interactions', model: 'gemini-3.7-flash',
      models: ['gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-2.5-flash', 'gemini-2.5-flash-lite', 'gemini-2.5-pro'],
      help: 'Clé API Google AI : https://aistudio.google.com/apikey'
    },
    claude: {
      label: 'Claude', endpoint: 'https://api.anthropic.com/v1/messages', model: 'claude-sonnet-5',
      models: ['claude-opus-5', 'claude-sonnet-5', 'claude-haiku-4-5-20251001', 'claude-sonnet-4-6', 'claude-opus-4-8', 'claude-opus-4-7', 'claude-opus-4-6'],
      help: 'Clé API Claude : https://console.anthropic.com/settings/keys'
    },
    mistral: {
      label: 'Mistral AI', endpoint: 'https://api.mistral.ai/v1/chat/completions', model: 'mistral-small-latest',
      models: ['mistral-medium-latest', 'mistral-large-latest', 'mistral-small-latest'],
      help: 'Clé API Mistral : https://console.mistral.ai/api-keys/'
    }
  };

  const DEFAULTS = Object.entries(PROVIDERS).map(([provider, p]) => ({
    id: provider, name: p.label, provider, endpoint: p.endpoint, model: p.model, apiKey: ''
  }));

  function readJSON(key, fallback) {
    try { const v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; }
    catch (_) { return fallback; }
  }
  function writeJSON(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); return true; }
    catch (_) { return false; }
  }
  function profiles() {
    const stored = readJSON(STORAGE, null);
    if (!Array.isArray(stored)) {
      writeJSON(STORAGE, DEFAULTS);
      return DEFAULTS.map((p) => ({ ...p }));
    }
    const merged = DEFAULTS.map((base) => {
      const saved = stored.find((p) => p.id === base.id);
      if (!saved) return { ...base };
      // Migration automatique des modèles Claude intégrés utilisés par les profils Web précédents.
      const oldModels = { openai: ['gpt-6.3-astra'], gemini: ['gemini-3.8-flash'], claude: ['claude-sonnet-5-6', 'claude-sonnet-5-5'] };
      const migrated = (oldModels[base.id] || []).includes(saved.model)
        ? { ...saved, model: base.model }
        : saved;
      return { ...base, ...migrated };
    });
    stored.filter((p) => !merged.some((x) => x.id === p.id)).forEach((p) => merged.push(p));
    return merged;
  }
  function saveProfiles(list) { return writeJSON(STORAGE, list); }
  function activeId() {
    const list = profiles();
    const id = localStorage.getItem(ACTIVE);
    return list.some((p) => p.id === id) ? id : list[0].id;
  }
  function activeProfile() { return profiles().find((p) => p.id === activeId()) || profiles()[0]; }
  function getHistory(id) { return readJSON(HISTORY_PREFIX + id, []); }
  function putHistory(id, items) { writeJSON(HISTORY_PREFIX + id, items.slice(-40)); }
  const ASSISTANT_DEFAULTS = {
    level: 'Standard', style: 'Normal',
    include_block: true, include_diagram: false, include_code: false,
    include_libraries: false, include_board: false, include_port: false,
    include_compile_errors: false, include_serial: false,
    include_app_settings: true, debug: false,
    voice_input: true, read_responses: true, auto_read: false
  };
  function getAssistantSettings(id = (panelProfileId || activeId())) {
    return Object.assign({}, ASSISTANT_DEFAULTS, readJSON(ASSISTANT_SETTINGS_PREFIX + id, {}));
  }
  function saveAssistantSettings(id, value) {
    return writeJSON(ASSISTANT_SETTINGS_PREFIX + id, Object.assign({}, ASSISTANT_DEFAULTS, value));
  }
  function getContextOptions(id = (panelProfileId || activeId())) {
    const a = getAssistantSettings(id);
    return {
      project: !!a.include_diagram,
      selected: !!a.include_block,
      code: !!a.include_code,
      libraries: !!a.include_libraries,
      board: !!a.include_board,
      port: !!a.include_port,
      compileErrors: !!a.include_compile_errors,
      serial: !!a.include_serial,
      appSettings: !!a.include_app_settings
    };
  }
  function getSessions(id) { return readJSON(SESSION_PREFIX + id, []); }
  function saveSessions(id, list) { return writeJSON(SESSION_PREFIX + id, list.slice(-30)); }

  function studio() { return root.UnoStudio || null; }
  function selectedNode() {
    try { return studio()?.editor?.currentSelection?.() || null; } catch (_) { return null; }
  }
  function contextText(extra) {
    const s = studio();
    const opts = getContextOptions();
    const out = [];
    if (extra) out.push('CONTEXTE DEMANDÉ :\n' + extra);
    if (!s) return out.join('\n\n');

    if (opts.project) {
      try {
        const data = s.serialize();
        const nodeLines = (data.nodes || []).map((n, i) => `${i + 1}. ${n.title || n.kind} [${n.kind}] — ${JSON.stringify(n.params || n.p || {})}`);
        const edges = (data.connections || []).map((c) => `${c.from || c.source} → ${c.to || c.target}${c.branch ? ` (${c.branch})` : ''}`);
        out.push(`ORGANIGRAMME : ${data.project || 'Sans nom'}\nBlocs : ${(data.nodes || []).length}\nLiaisons : ${(data.connections || []).length}\n${nodeLines.join('\n')}\nLIAISONS :\n${edges.join('\n')}`);
      } catch (_) {}
    }
    if (opts.selected) {
      const n = selectedNode();
      if (n && n.kind) out.push(`BLOC SÉLECTIONNÉ : ${n.title || n.kind}\nType : ${n.kind}\nCatégorie : ${n.cat || ''}\nParamètres : ${JSON.stringify(n.p || {})}`);
    }
    if (opts.code) {
      const code = $('#code')?.textContent || s.S?.lastCode || '';
      if (code) out.push('CODE ARDUINO GÉNÉRÉ :\n```cpp\n' + code.slice(0, 18000) + '\n```');
    }
    if (opts.libraries) {
      const libs = s.S?.integrated ? Object.keys(s.S.integrated).filter((k) => s.S.integrated[k]) : [];
      out.push('BIBLIOTHÈQUES / MODULES ACTIVÉS :\n' + (libs.join(', ') || 'Aucune information disponible.'));
    }
    if (opts.board) {
      const board = $('#board-name')?.textContent || $('#board')?.value || s.S?.prefs?.board || 'Arduino UNO (par défaut)';
      out.push('CARTE CIBLE : ' + board);
    }
    if (opts.port) {
      const port = $('#port')?.value || 'Aucun port sélectionné';
      out.push('PORT SÉRIE : ' + port);
    }
    if (opts.compileErrors) {
      const last = s.S?.lastCompileError || s.S?.compileError || '';
      const status = $('#status')?.textContent || '';
      out.push('DERNIÈRES ERREURS DE COMPILATION :\n' + (last || (/erreur|échec|error/i.test(status) ? status : 'Aucune erreur disponible dans la session Web.')));
    }
    if (opts.serial) {
      const serial = $('#monitor')?.textContent || '';
      out.push('DERNIERS MESSAGES DU MONITEUR SÉRIE :\n' + (serial.slice(-5000) || 'Aucune donnée série disponible.'));
    }
    if (opts.appSettings) {
      const prefs = s.S?.prefs || {};
      const safe = {};
      ['mode', 'show_grid', 'repeat_frames_always', 'schema_style', 'autosave', 'autosave_seconds'].forEach((key) => {
        if (key in prefs) safe[key] = prefs[key];
      });
      out.push('RÉGLAGES DE UNO STUDIO (lecture seule) :\n' + JSON.stringify(safe));
    }
    const catalog = root.UNO_BLOCKS?.CATS;
    if (catalog) {
      const kinds = Object.entries(catalog).flatMap(([category, items]) => (items || []).map((item) => `${item[1]} (${category})`));
      if (kinds.length) out.push('TYPES DE BLOCS WEB DISPONIBLES :\n' + kinds.join(', '));
    }
    out.push('N’invente pas les titres existants. Toute proposition de modification est présentée avant application.');
    return out.join('\n\n');
  }

  function systemPrompt() {
    return `Tu es l'assistant intégré de UNO Studio, un environnement de programmation visuelle pour Arduino. Réponds en français, clairement et avec des étapes pratiques. Aide à comprendre les blocs, le code Arduino, les broches, les capteurs, les bibliothèques et les erreurs. Lorsque tu proposes du code, précise où le placer et les précautions matérielles. Ne prétends jamais avoir modifié le projet : tu ne peux que proposer des changements. Si l'utilisateur demande une modification du logigramme, propose-la dans un bloc JSON balisé exactement ainsi : [UNO_PROPOSAL]{"message":"résumé de la modification","operations":[{"type":"set_param","title":"titre exact du bloc","params":{"broche":"8"}},{"type":"add_block","block":{"kind":"delay","title":"Attendre","params":{"millisecondes":"500"}},"after":"titre exact du bloc précédent"},{"type":"delete_block","title":"titre exact"},{"type":"move_block","title":"titre exact","x":300,"y":200},{"type":"connect","from":"titre exact source","to":"titre exact destination","branch":"out"}]}[/UNO_PROPOSAL]. Les titres de blocs existants doivent correspondre exactement au contexte du projet. Les types autorisés sont set_param, add_block, delete_block, move_block et connect. N'écris jamais ce format si l'utilisateur ne demande pas de changement du logigramme. Les modifications ne seront appliquées qu'après validation explicite de l'utilisateur dans UNO Studio.`;
  }

  function flattenText(value) {
    if (typeof value === 'string') return value;
    if (Array.isArray(value)) return value.map(flattenText).filter(Boolean).join('\n');
    if (value && typeof value === 'object') {
      if (typeof value.text === 'string') return value.text;
      if (typeof value.output_text === 'string') return value.output_text;
      if (Array.isArray(value.content)) return flattenText(value.content);
    }
    return '';
  }

  async function fetchJSON(url, headers, body) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 65000);
    try {
      const response = await fetch(url, {
        method: 'POST', mode: 'cors', cache: 'no-store',
        headers: { 'Content-Type': 'application/json', ...headers },
        body: JSON.stringify(body), signal: controller.signal
      });
      const raw = await response.text();
      let json;
      try { json = raw ? JSON.parse(raw) : {}; }
      catch (_) { throw new Error(`Réponse non JSON du fournisseur (HTTP ${response.status}) : ${raw.slice(0, 500)}`); }
      if (!response.ok) {
        const message = json?.error?.message || json?.message || raw || `HTTP ${response.status}`;
        throw new Error(`${message} (HTTP ${response.status})`);
      }
      return json;
    } catch (error) {
      if (error.name === 'AbortError') throw new Error('Délai dépassé après 65 secondes. Vérifie le fournisseur IA et ta connexion.');
      if (error instanceof TypeError && /fetch/i.test(error.message)) {
        throw new Error('Impossible de joindre le service IA depuis le navigateur (réseau ou CORS). Vérifie le fournisseur, le domaine autorisé et réessaie.');
      }
      throw error;
    } finally { clearTimeout(timer); }
  }

  async function callProvider(profile, messages, testOnly = false) {
    if (!profile?.apiKey?.trim()) throw new Error(`Aucune clé API enregistrée pour ${profile?.name || 'ce profil'}. Ouvre les paramètres de l'assistant IA.`);
    const p = profile.provider;
    const endpoint = (profile.endpoint || PROVIDERS[p]?.endpoint || '').trim();
    const model = (profile.model || '').trim();
    if (!endpoint || !model) throw new Error('Le point d’accès et le modèle doivent être renseignés.');

    const sys = systemPrompt();
    const transcript = messages.map((m) => `${m.role === 'assistant' ? 'ASSISTANT' : 'UTILISATEUR'} :\n${m.content}`).join('\n\n');
    const prompt = `${sys}\n\n${transcript}`;

    if (p === 'openai') {
      const json = await fetchJSON(endpoint, { Authorization: `Bearer ${profile.apiKey}` }, {
        model,
        input: prompt
      });
      const text = json.output_text || (json.output || []).flatMap((o) => o.content || []).map((c) => c.text || '').filter(Boolean).join('\n');
      if (!text) throw new Error('OpenAI a répondu, mais aucun texte n’a été trouvé dans la réponse.');
      return text;
    }

    if (p === 'gemini') {
      const json = await fetchJSON(endpoint, { 'x-goog-api-key': profile.apiKey }, {
        model, input: prompt, store: false
      });
      const modelSteps = (json.steps || []).filter((step) => step.type === 'model_output');
      const text = json.output_text || modelSteps.flatMap((step) => step.content || []).map((c) => c.text || '').filter(Boolean).join('\n');
      if (!text) throw new Error('Gemini a répondu, mais aucun texte n’a été trouvé. Vérifie le modèle choisi.');
      return text;
    }

    if (p === 'claude') {
      const json = await fetchJSON(endpoint, {
        'x-api-key': profile.apiKey,
        'anthropic-version': '2023-06-01',
        'anthropic-dangerous-direct-browser-access': 'true'
      }, {
        model, max_tokens: 2048,
        system: sys,
        messages: messages.map((m) => ({ role: m.role, content: m.content }))
      });
      const text = flattenText(json.content);
      if (!text) throw new Error('Claude a répondu, mais aucun texte n’a été trouvé.');
      return text;
    }

    if (p === 'mistral') {
      const json = await fetchJSON(endpoint, { Authorization: `Bearer ${profile.apiKey}` }, {
        model,
        messages: [
          { role: 'system', content: sys },
          ...messages.map((m) => ({ role: m.role, content: m.content }))
        ]
      });
      const text = flattenText(json.choices?.[0]?.message?.content);
      if (!text) throw new Error('Mistral a répondu, mais aucun texte n’a été trouvé.');
      return text;
    }

    if (p === 'openai-compatible') {
      const json = await fetchJSON(endpoint, { Authorization: `Bearer ${profile.apiKey}` }, {
        model, messages: [ { role: 'system', content: sys }, ...messages ]
      });
      const text = flattenText(json.choices?.[0]?.message?.content);
      if (!text) throw new Error('Le fournisseur compatible OpenAI n’a renvoyé aucun texte.');
      return text;
    }

    throw new Error('Fournisseur IA inconnu.');
  }

  function markdownSafe(text) {
    const escaped = esc(text);
    return escaped
      .replace(/```([\w+-]*)\n([\s\S]*?)```/g, (_, lang, code) => `<pre><code>${code}</code></pre>`)
      .replace(/`([^`\n]+)`/g, '<code>$1</code>')
      .replace(/^### (.+)$/gm, '<h4>$1</h4>')
      .replace(/^## (.+)$/gm, '<h4>$1</h4>')
      .replace(/^# (.+)$/gm, '<h3>$1</h3>')
      .replace(/^[-*] (.+)$/gm, '<li>$1</li>')
      .replace(/(?:<li>[\s\S]*?<\/li>\n?)+/g, (m) => `<ul>${m}</ul>`)
      .split(/\n\n+/).map((part) => /^(<h[34]>|<pre>|<ul>)/.test(part.trim()) ? part : `<p>${part.replace(/\n/g, '<br>')}</p>`).join('');
  }

  let mounted = false;
  let busy = false;
  let panelProfileId = null;

  function extractProposal(text) {
    const raw = String(text || '');
    const match = raw.match(/\[UNO_PROPOSAL\]([\s\S]*?)\[\/UNO_PROPOSAL\]/i);
    if (!match) return null;
    let body = match[1].trim().replace(/^```(?:json)?\s*/i, '').replace(/\s*```$/, '');
    try {
      const parsed = JSON.parse(body);
      if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return null;
      return parsed;
    } catch (_) { return null; }
  }

  function stripProposal(text) {
    return String(text || '')
      .replace(/```(?:json)?\s*\[UNO_PROPOSAL\][\s\S]*?\[\/UNO_PROPOSAL\]\s*```/gi, '')
      .replace(/\[UNO_PROPOSAL\][\s\S]*?\[\/UNO_PROPOSAL\]/gi, '')
      .trim();
  }

  function proposalOperations(payload) {
    const ops = payload?.operations || payload?.ops || payload?.modifications || payload?.changes || payload?.actions || [];
    return Array.isArray(ops) ? ops.filter((x) => x && typeof x === 'object').slice(0, 80) : [];
  }

  function describeProposal(payload) {
    const ops = proposalOperations(payload);
    if (!ops.length) return ['Aucune opération de logigramme exploitable.'];
    return ops.map((op) => {
      const type = String(op.type || op.action || op.op || '').toLowerCase();
      const title = op.title || op.name || op.block?.title || op.block?.kind || 'bloc';
      if (['set_param', 'setparam', 'set', 'modify', 'update'].includes(type)) {
        return `Modifier « ${title} » : ${Object.entries(op.params || op.set || {}).map(([k,v]) => `${k} = ${v}`).join(', ') || 'paramètres'}`;
      }
      if (['add_block', 'addblock', 'add', 'insert', 'create'].includes(type)) {
        const b = op.block || op;
        return `Ajouter « ${b.title || b.kind || 'bloc'} »${op.after ? ` après « ${op.after} »` : ''}`;
      }
      if (['delete_block', 'deleteblock', 'delete', 'remove'].includes(type)) return `Supprimer « ${title} »`;
      if (['move_block', 'moveblock', 'move'].includes(type)) return `Déplacer « ${title} »`;
      if (['connect', 'link', 'relier'].includes(type)) return `Relier « ${op.from || op.source} » à « ${op.to || op.target} » (${op.branch || 'out'})`;
      return `Opération non reconnue : ${type || 'inconnue'}`;
    });
  }

  function findProposalNode(editor, ref) {
    if (ref && typeof ref === 'object') ref = ref.title || ref.name || ref.id;
    if (typeof ref === 'number' && Number.isInteger(ref) && editor.nodes[ref]) return editor.nodes[ref];
    const text = String(ref || '').trim();
    if (!text) return null;
    const norm = (v) => String(v || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '');
    const exact = editor.nodes.find((n) => n.title === text);
    if (exact) return exact;
    const wanted = norm(text);
    const matches = editor.nodes.filter((n) => norm(n.title) === wanted);
    if (matches.length === 1) return matches[0];
    const partial = editor.nodes.filter((n) => norm(n.title).includes(wanted) || wanted.includes(norm(n.title)));
    return partial.length === 1 ? partial[0] : null;
  }

  function blockCategory(kind) {
    const cats = root.UNO_BLOCKS?.CATS || {};
    for (const [category, items] of Object.entries(cats)) {
      if ((items || []).some((item) => item[1] === kind)) return category;
    }
    return kind === 'custom' ? 'PERSONNALISÉ' : 'AUTRE';
  }

  function applyProposal(payload) {
    const s = studio();
    const editor = s?.editor;
    if (!editor) throw new Error('L’éditeur UNO Studio n’est pas disponible.');
    const ops = proposalOperations(payload);
    if (!ops.length) throw new Error('Cette proposition ne contient aucune opération exploitable.');
    const allowed = new Set(Object.keys(root.UNO_BLOCKS?.DEFAULTS || {}));
    if (root.UNO_BLOCKS?.CATS) Object.values(root.UNO_BLOCKS.CATS).flat().forEach((item) => allowed.add(item[1]));
    const applied = [];
    const report = [];
    for (const op of ops) {
      const type = String(op.type || op.action || op.op || '').toLowerCase();
      if (['set_param', 'setparam', 'set', 'modify', 'update'].includes(type)) {
        const node = findProposalNode(editor, op.title || op.name || op.block);
        if (!node) { report.push(`Bloc introuvable ou ambigu : ${op.title || op.name || ''}`); continue; }
        const values = op.params || op.set || op.parametres;
        if (!values || typeof values !== 'object' || Array.isArray(values)) { report.push(`Paramètres invalides pour ${node.title}.`); continue; }
        const keys = new Set([...Object.keys(node.p || {}), ...Object.keys(root.UNO_BLOCKS?.DEFAULTS?.[node.kind] || {})]);
        const aliases = { pin: 'broche', pin_number: 'broche', numero: 'broche', state: 'etat', condition: 'expression', text: 'texte', name: 'nom', value: 'valeur', angle_servo: 'angle', times: 'fois' };
        for (const [key, value] of Object.entries(values)) {
          const actual = keys.has(key) ? key : aliases[key] || [...keys].find((k) => k.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() === key.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase());
          if (!actual || !keys.has(actual)) { report.push(`Paramètre ignoré (${key}) sur ${node.title}.`); continue; }
          node.p[actual] = String(value);
        }
        editor.refreshNode(node);
        applied.push(node);
      } else if (['add_block', 'addblock', 'add', 'insert', 'create'].includes(type)) {
        const b = op.block && typeof op.block === 'object' ? op.block : op;
        const kind = String(b.kind || '');
        if (!allowed.has(kind)) { report.push(`Type de bloc non disponible : ${kind || '(vide)'}.`); continue; }
        const title = String(b.title || b.label || kind).slice(0, 100);
        const after = findProposalNode(editor, op.after);
        const baseX = after ? after.x + 300 : (editor.nodes.length ? Math.max(...editor.nodes.map((n) => n.x)) + 300 : 150);
        const baseY = after ? after.y : 150;
        const x = Number.isFinite(Number(b.x)) ? Number(b.x) : baseX;
        const y = Number.isFinite(Number(b.y)) ? Number(b.y) : baseY;
        const node = editor.addNode(title, kind, b.cat || b.category || blockCategory(kind), b.params || {}, b.code || '', [Math.max(-10000, Math.min(10000, x)), Math.max(-10000, Math.min(10000, y))], b.color, { silent: true });
        applied.push(node);
        if (after && editor.connect && op.branch) editor.connect(after, node, ['oui', 'non'].includes(op.branch) ? op.branch : 'out');
      } else if (['delete_block', 'deleteblock', 'delete', 'remove'].includes(type)) {
        const node = findProposalNode(editor, op.title || op.name || op.block);
        if (!node) { report.push(`Bloc à supprimer introuvable ou ambigu : ${op.title || op.name || ''}`); continue; }
        editor.removeNode(node);
        applied.push(node);
      } else if (['move_block', 'moveblock', 'move'].includes(type)) {
        const node = findProposalNode(editor, op.title || op.name || op.block);
        if (!node) { report.push(`Bloc à déplacer introuvable ou ambigu : ${op.title || op.name || ''}`); continue; }
        const x = Number(op.x), y = Number(op.y);
        if (!Number.isFinite(x) || !Number.isFinite(y)) { report.push(`Coordonnées invalides pour ${node.title}.`); continue; }
        node.x = Math.max(-10000, Math.min(10000, x));
        node.y = Math.max(-10000, Math.min(10000, y));
        editor.refreshNode(node);
        applied.push(node);
      } else if (['connect', 'link', 'relier'].includes(type)) {
        const from = findProposalNode(editor, op.from || op.source);
        const to = findProposalNode(editor, op.to || op.target);
        if (!from || !to) { report.push(`Liaison introuvable ou ambiguë : ${op.from || op.source} → ${op.to || op.target}.`); continue; }
        const branch = ['oui', 'non'].includes(String(op.branch || '').toLowerCase()) ? String(op.branch).toLowerCase() : 'out';
        const wire = editor.connect(from, to, branch);
        if (wire) applied.push(to); else report.push(`Liaison refusée entre ${from.title} et ${to.title}.`);
      } else {
        report.push(`Type d’opération non reconnu : ${type || '(vide)'}.`);
      }
    }
    if (applied.length) {
      editor.setSelection([...new Set(applied.filter((n) => editor.nodes.includes(n)))]);
      editor._changed();
      s.generate();
      s.S.dirty = true;
    }
    return { count: applied.length, report };
  }

  function showProposalDialog(payload) {
    const overlay = document.createElement('div');
    overlay.className = 'uno-feature-overlay';
    const lines = describeProposal(payload);
    overlay.innerHTML = `
      <section class="uno-feature-dialog uno-ai-proposal-dialog" role="dialog" aria-modal="true" aria-label="Proposition de modification IA">
        <header><div><h2>Proposition de l’assistant IA</h2><p>${esc(payload.message || 'Modifications proposées au logigramme.')}</p></div><button type="button" class="sq" data-close aria-label="Fermer">×</button></header>
        <div class="uno-feature-dialog-body"><p>Rien n’est modifié avant validation. Tu pourras annuler avec Ctrl+Z.</p><ol>${lines.map((line) => `<li>${esc(line)}</li>`).join('')}</ol>${payload.code ? `<h3>Code Arduino proposé</h3><pre class="uno-ai-proposal-code"><code>${esc(payload.code)}</code></pre><p>Le code libre n’est pas injecté automatiquement dans l’organigramme. Les opérations sur les blocs, elles, seront appliquées.</p>` : ''}<div class="uno-ai-proposal-result" aria-live="polite"></div></div>
        <footer><button type="button" data-close>Annuler</button><span class="spacer"></span><button type="button" class="primary" data-apply>Appliquer les modifications</button></footer>
      </section>`;
    document.body.appendChild(overlay);
    const close = () => overlay.remove();
    overlay.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', close));
    overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
    overlay.querySelector('[data-apply]').addEventListener('click', () => {
      const result = overlay.querySelector('.uno-ai-proposal-result');
      const applyBtn = overlay.querySelector('[data-apply]');
      applyBtn.disabled = true;
      try {
        const outcome = applyProposal(payload);
        result.textContent = `${outcome.count} modification(s) appliquée(s).${outcome.report.length ? ' À vérifier : ' + outcome.report.join(' ; ') : ''}`;
        result.dataset.state = outcome.count ? 'ok' : 'error';
        if (outcome.count) setTimeout(close, 1500);
      } catch (error) {
        result.textContent = error.message;
        result.dataset.state = 'error';
        applyBtn.disabled = false;
      }
    });
  }

  function renderMessages() {
    const box = $('#uno-ai-messages');
    if (!box) return;
    const id = panelProfileId || activeId();
    const items = getHistory(id);
    if (!items.length) {
      box.innerHTML = `<div class="uno-ai-empty"><div class="uno-ai-empty-mark">✦</div><strong>Bonjour, je suis l’assistant UNO Studio.</strong><span>Je peux expliquer un bloc, analyser ton organigramme, vérifier ton code Arduino et proposer des modifications que tu peux valider avant application.</span><small>Configure une clé API dans les paramètres pour commencer.</small></div>`;
    } else {
      box.innerHTML = items.map((m, index) => {
        const proposal = m.role === 'assistant' ? extractProposal(m.content) : null;
        const visibleText = proposal ? stripProposal(m.content) : m.content;
        const actions = proposal ? `<div class="uno-ai-proposal-actions"><button type="button" data-ai-proposal="${index}" data-action="view">Voir la proposition</button><button type="button" class="primary" data-ai-proposal="${index}" data-action="apply">Appliquer</button></div>` : '';
        return `<article class="uno-ai-msg ${m.role === 'assistant' ? 'assistant' : 'user'}"><div class="uno-ai-msg-head"><span>${m.role === 'assistant' ? esc(profileName(id)) : 'Vous'}</span><span>${esc(m.time || '')}</span></div><div class="uno-ai-msg-body">${markdownSafe(visibleText)}</div>${actions}</article>`;
      }).join('');
    }
    box.scrollTop = box.scrollHeight;
  }

  function startNewDiscussion() {
    const id = panelProfileId || activeId();
    const current = getHistory(id);
    if (current.length) {
      const firstUser = current.find((m) => m.role === 'user');
      const title = String(firstUser?.content || 'Discussion').split('\n')[0].replace(/^CONTEXTE.*$/i, '').trim().slice(0, 64) || 'Discussion';
      const archived = getSessions(id);
      archived.push({ id: 'session-' + Date.now().toString(36), title, savedAt: new Date().toISOString(), messages: current });
      saveSessions(id, archived);
    }
    putHistory(id, []);
    renderMessages();
    $('#uno-ai-input')?.focus();
  }

  function openHistory() {
    const id = panelProfileId || activeId();
    const sessions = getSessions(id).slice().reverse();
    const overlay = document.createElement('div');
    overlay.className = 'uno-feature-overlay';
    overlay.innerHTML = `
      <section class="uno-feature-dialog uno-ai-history-dialog" role="dialog" aria-modal="true" aria-label="Historique des discussions">
        <header><div><h2>Historique des discussions</h2><p>${esc(profileName(id))} · conversations conservées dans ce navigateur</p></div><button type="button" class="sq" data-close aria-label="Fermer">×</button></header>
        <div class="uno-feature-dialog-body"><input id="uno-ai-history-search" type="search" placeholder="Rechercher une discussion…"><div class="uno-ai-history-list" id="uno-ai-history-list"></div></div>
        <footer><span class="spacer"></span><button type="button" data-close>Fermer</button></footer>
      </section>`;
    document.body.appendChild(overlay);
    const list = $('#uno-ai-history-list', overlay);
    const paint = (q = '') => {
      const filtered = sessions.filter((session) => (session.title + ' ' + session.messages.map((m) => m.content).join(' ')).toLowerCase().includes(q.toLowerCase()));
      list.innerHTML = filtered.length ? filtered.map((session) => `<button type="button" class="uno-ai-history-item" data-session="${esc(session.id)}"><strong>${esc(session.title)}</strong><small>${new Date(session.savedAt).toLocaleString('fr-FR')} · ${session.messages.length} message(s)</small><span>${esc((session.messages.find((m) => m.role === 'user')?.content || '').slice(0, 150))}</span></button>`).join('') : '<div class="uno-ai-history-empty">Aucune ancienne discussion pour ce profil.</div>';
    };
    paint();
    $('#uno-ai-history-search', overlay).addEventListener('input', (e) => paint(e.target.value));
    const close = () => overlay.remove();
    overlay.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', close));
    overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
    list.addEventListener('click', (e) => {
      const item = e.target.closest('[data-session]');
      if (!item) return;
      const session = sessions.find((s) => s.id === item.dataset.session);
      if (!session) return;
      const current = getHistory(id);
      if (current.length) {
        const archived = getSessions(id);
        archived.push({ id: 'session-' + Date.now().toString(36), title: 'Discussion précédente', savedAt: new Date().toISOString(), messages: current });
        saveSessions(id, archived);
      }
      putHistory(id, session.messages);
      saveSessions(id, getSessions(id).filter((s) => s.id !== session.id));
      renderMessages();
      close();
    });
  }

  function profileName(id) { return profiles().find((p) => p.id === id)?.name || 'Assistant IA'; }
  function setBusy(value) {
    busy = value;
    const send = $('#uno-ai-send');
    const input = $('#uno-ai-input');
    if (send) send.disabled = value;
    if (input) input.disabled = value;
    const typ = $('#uno-ai-typing');
    if (typ) typ.hidden = !value;
  }

  function mount() {
    const host = $('#right-ai');
    if (!host) return;
    host.innerHTML = `
      <section class="uno-ai-panel">
        <header class="uno-ai-head v38-ai-head">
          <span class="uno-ai-brand-mark" aria-hidden="true">✦</span>
          <strong class="uno-ai-brand-title">Assistant IA</strong>
          <select class="uno-ai-profile" id="uno-ai-profile" aria-label="Changer de profil IA"></select>
          <div class="uno-ai-head-actions">
            <button type="button" class="sq" id="uno-ai-new" title="Nouvelle discussion">＋</button>
            <button type="button" class="sq" id="uno-ai-history" title="Historique des discussions">◷</button>
            <button type="button" class="uno-ai-options-button" id="uno-ai-options-button">☷ <span>Options</span></button>
            <button type="button" class="sq" id="uno-ai-back" title="Revenir aux propriétés">×</button>
          </div>
        </header>
        <div class="uno-ai-options-menu" id="uno-ai-options-menu" hidden>
          <div class="uno-ai-options-title">ACTIONS RAPIDES</div>
          <button type="button" data-uno-ai-quick="selected">💡 Expliquer le bloc sélectionné</button>
          <button type="button" data-uno-ai-quick="program">🧪 Tester mon programme</button>
          <div class="uno-ai-options-title">CONTEXTE ENVOYÉ À L’IA</div>
          <label><input type="checkbox" data-uno-ai-context="include_block"> Bloc sélectionné</label>
          <label><input type="checkbox" data-uno-ai-context="include_diagram"> Organigramme complet</label>
          <label><input type="checkbox" data-uno-ai-context="include_code"> Code Arduino généré</label>
          <label><input type="checkbox" data-uno-ai-context="include_libraries"> Bibliothèques utilisées</label>
          <label><input type="checkbox" data-uno-ai-context="include_board"> Carte Arduino</label>
          <label><input type="checkbox" data-uno-ai-context="include_port"> Port sélectionné</label>
          <label><input type="checkbox" data-uno-ai-context="include_compile_errors"> Dernières erreurs de compilation</label>
          <label><input type="checkbox" data-uno-ai-context="include_serial"> Messages du moniteur série</label>
          <label><input type="checkbox" data-uno-ai-context="include_app_settings"> Réglages de UNO Studio</label>
          <button type="button" data-uno-ai-open-settings>⚙ Paramètres de l’IA</button>
        </div>
        <div class="uno-ai-messages" id="uno-ai-messages"></div>
        <div class="uno-ai-typing" id="uno-ai-typing" hidden><i></i><i></i><i></i><span>Réponse en cours…</span></div>
        <div class="uno-ai-compose">
          <textarea id="uno-ai-input" rows="3" placeholder="Pose ta question à l’assistant…"></textarea>
          <button type="button" class="primary" id="uno-ai-send">➤ Envoyer</button>
        </div>
        <div class="uno-ai-footnote">Les clés API et les discussions sont conservées dans ce navigateur. Elles ne sont pas synchronisées avec le compte Google.</div>
      </section>`;
    mounted = true;
    const select = $('#uno-ai-profile');
    refreshProfileSelect();
    select.addEventListener('change', () => {
      panelProfileId = select.value;
      localStorage.setItem(ACTIVE, panelProfileId);
      renderMessages();
      syncContextChecks();
    });
    $('#uno-ai-back').addEventListener('click', () => {
      $('#right-ai').hidden = true;
      $('#right-info').hidden = false;
      document.body.classList.remove('mobile-right-open');
    });
    $('#uno-ai-new').addEventListener('click', startNewDiscussion);
    $('#uno-ai-history').addEventListener('click', openHistory);
    $('#uno-ai-options-button').addEventListener('click', () => {
      const options = $('#uno-ai-options-menu');
      options.hidden = !options.hidden;
      if (!options.hidden) syncContextChecks();
    });
    $('#uno-ai-send').addEventListener('click', () => sendFromInput());
    $('#uno-ai-input').addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendFromInput(); }
    });
    host.addEventListener('click', (e) => {
      const proposalButton = e.target.closest('[data-ai-proposal]');
      if (proposalButton) {
        const index = Number(proposalButton.dataset.aiProposal);
        const history = getHistory(panelProfileId || activeId());
        const message = history[index];
        const proposal = message?.role === 'assistant' ? extractProposal(message.content) : null;
        if (!proposal) { alert('La proposition IA est illisible ou incomplète. Demande à l’assistant de la reformuler.'); return; }
        if (proposalButton.dataset.action === 'apply') showProposalDialog(proposal);
        else showProposalDialog({ ...proposal, message: `Aperçu : ${proposal.message || 'Modification proposée.'}` });
        return;
      }
      const quick = e.target.closest('[data-uno-ai-quick]');
      if (quick) {
        $('#uno-ai-options-menu').hidden = true;
        if (quick.dataset.unoAiQuick === 'selected') explainSelected();
        else analyzeProgram();
        return;
      }
      if (e.target.closest('[data-uno-ai-open-settings]')) {
        $('#uno-ai-options-menu').hidden = true;
        openSettings();
      }
    });
    host.addEventListener('change', (e) => {
      const key = e.target.dataset.unoAiContext;
      if (!key) return;
      const id = panelProfileId || activeId();
      const settings = getAssistantSettings(id);
      settings[key] = e.target.checked;
      saveAssistantSettings(id, settings);
    });
    document.addEventListener('pointerdown', (event) => {
      const options = $('#uno-ai-options-menu');
      if (options && !options.hidden && !options.contains(event.target) && !$('#uno-ai-options-button')?.contains(event.target)) options.hidden = true;
    });
    syncContextChecks();
    renderMessages();
  }

  function syncContextChecks() {
    const id = panelProfileId || activeId();
    const settings = getAssistantSettings(id);
    document.querySelectorAll('#uno-ai-options-menu [data-uno-ai-context]').forEach((input) => {
      input.checked = !!settings[input.dataset.unoAiContext];
    });
  }

  function refreshProfileSelect() {
    const select = $('#uno-ai-profile');
    if (!select) return;
    const list = profiles();
    const selected = panelProfileId || activeId();
    select.innerHTML = list.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
    panelProfileId = list.some((p) => p.id === selected) ? selected : list[0].id;
    select.value = panelProfileId;
  }

  function showPanel(open = true) {
    if (!mounted) mount();
    const ai = $('#right-ai'), info = $('#right-info');
    if (!ai || !info) return;
    ai.hidden = !open;
    info.hidden = open;
    if (open) {
      document.body.classList.remove('right-hidden');
      if (matchMedia('(max-width:560px)').matches) document.body.classList.add('mobile-right-open');
      refreshProfileSelect();
      renderMessages();
      setTimeout(() => $('#uno-ai-input')?.focus(), 30);
    }
  }

  function togglePanel() {
    const ai = $('#right-ai');
    showPanel(!ai || ai.hidden);
  }

  function addMessage(role, content) {
    const id = panelProfileId || activeId();
    const history = getHistory(id);
    history.push({ role, content, time: new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) });
    putHistory(id, history);
    renderMessages();
  }

  async function sendMessage(text, extraContext) {
    const prompt = String(text || '').trim();
    if (!prompt || busy) return;
    const profile = profiles().find((p) => p.id === (panelProfileId || activeId()));
    if (!profile?.apiKey?.trim()) {
      showPanel(true);
      openSettings();
      throw new Error(`Ajoute d’abord une clé API pour ${profile?.name || 'le profil IA'}.`);
    }
    showPanel(true);
    const ctx = contextText(extraContext);
    const userContent = ctx ? `${prompt}\n\n--- CONTEXTE DU PROJET ---\n${ctx}` : prompt;
    const history = getHistory(profile.id);
    const requestMessages = [...history.slice(-12), { role: 'user', content: userContent }];
    addMessage('user', prompt);
    setBusy(true);
    try {
      const answer = await callProvider(profile, requestMessages);
      addMessage('assistant', answer || '(Réponse vide)');
      if (root.UnoStudio?.S?.prefs?.read_responses && 'speechSynthesis' in root && root.UnoStudio.S.prefs.auto_read) {
        const utterance = new SpeechSynthesisUtterance(answer);
        utterance.lang = 'fr-FR';
        speechSynthesis.cancel();
        speechSynthesis.speak(utterance);
      }
      return answer;
    } catch (error) {
      addMessage('assistant', `**Erreur :** ${error.message}`);
      throw error;
    } finally { setBusy(false); }
  }

  async function sendFromInput() {
    const input = $('#uno-ai-input');
    const text = input?.value.trim();
    if (!text || busy) return;
    input.value = '';
    try { await sendMessage(text); }
    catch (error) { console.warn('UNO Studio IA :', error); }
  }

  function explainSelected() {
    const n = selectedNode();
    if (!n) {
      showPanel(true);
      $('#uno-ai-input')?.focus();
      return sendMessage('Explique-moi le programme actuel et les blocs qui le composent.');
    }
    const details = `Bloc : ${n.title || n.kind}\nType : ${n.kind}\nParamètres : ${JSON.stringify(n.p || {})}`;
    return sendMessage('Explique-moi clairement ce bloc, son rôle, ses paramètres, son utilisation dans ce programme et les erreurs fréquentes à éviter. Donne un exemple pratique.', details).catch((e) => console.warn(e));
  }

  function analyzeProgram() {
    return sendMessage('Analyse mon programme UNO Studio. Identifie les problèmes possibles, les conflits de broches, les erreurs logiques, les bibliothèques nécessaires et les améliorations possibles. Ne modifie jamais directement le programme.', 'Effectue une analyse globale du projet et du code fourni.').catch((e) => console.warn(e));
  }

  function openSettings() {
    const list = profiles();
    const currentId = panelProfileId || activeId();
    const current = list.find((p) => p.id === currentId) || list[0];
    const overlay = document.createElement('div');
    overlay.className = 'uno-feature-overlay';
    overlay.innerHTML = `
      <section class="uno-feature-dialog uno-ai-settings-dialog v38-ai-settings-dialog" role="dialog" aria-modal="true" aria-label="Paramètres de l’assistant IA">
        <header><div><h2>PARAMÈTRES DE L’ASSISTANT IA</h2><p>Profils, clé API, modèles et comportement de l’assistant.</p></div><button type="button" class="sq" data-close aria-label="Fermer">×</button></header>
        <nav class="v38-ai-tabs" role="tablist">
          <button type="button" class="active" data-tab="key" role="tab" aria-selected="true">🔑 Clé API</button>
          <button type="button" data-tab="options" role="tab" aria-selected="false">⚙ Assistant &amp; options</button>
        </nav>
        <div class="uno-feature-dialog-body v38-ai-settings-body">
          <section class="v38-ai-tab-panel active" data-panel="key">
            <label class="v38-ai-profile-row">IA / Profil<select id="uno-ai-settings-profile">${list.map((p) => `<option value="${esc(p.id)}" ${p.id === current.id ? 'selected' : ''}>${esc(p.name)}</option>`).join('')}</select></label>
            <div class="v38-ai-settings-grid">
              <label>Nom du profil<div class="v38-ai-inline"><input id="uno-ai-name" maxlength="50"><button type="button" data-rename title="Renommer ce profil">✎</button></div></label>
              <label>Fournisseur<select id="uno-ai-provider">
                ${Object.entries(PROVIDERS).map(([id,p]) => `<option value="${id}">${esc(p.label)}</option>`).join('')}
                <option value="openai-compatible">Autre fournisseur (compatible OpenAI)</option>
              </select></label>
              <label>Modèle<input id="uno-ai-model" list="uno-ai-model-options" placeholder="Identifiant exact du modèle"><datalist id="uno-ai-model-options"></datalist></label>
              <label>URL API<input id="uno-ai-endpoint" spellcheck="false" placeholder="https://…"></label>
              <label class="wide">Clé API<div class="v38-ai-key-field"><input id="uno-ai-key" type="password" autocomplete="off" placeholder="Colle ta clé API ici"><button type="button" data-reveal aria-label="Afficher ou masquer la clé">◉</button></div></label>
            </div>
            <div class="v38-ai-key-status"><span id="uno-ai-valid-icon"></span><strong id="uno-ai-valid-text">Ajoute une clé API pour configurer cette IA.</strong></div>
            <p class="uno-ai-provider-note" id="uno-ai-provider-note"></p>
            <p class="uno-ai-security-note">Les clés API sont enregistrées uniquement dans le stockage local de ce navigateur. Elles ne sont pas envoyées à Firebase ni intégrées au code Arduino généré. Sur un autre appareil, configure ta clé séparément.</p>
          </section>
          <section class="v38-ai-tab-panel" data-panel="options" hidden>
            <div class="v38-ai-settings-grid options-grid">
              <label>Niveau d’assistance<select id="uno-ai-level"><option>Essentiel</option><option>Standard</option><option>Avancé</option><option>Expert Arduino</option></select></label>
              <label>Style des réponses<select id="uno-ai-style"><option>Simple</option><option>Normal</option><option>Détaillé</option><option>Tutoriel</option></select></label>
            </div>
            <fieldset class="v38-ai-context-fieldset"><legend>Ce que l’assistant peut voir</legend>
              <label><input type="checkbox" data-assistant-setting="include_block"> Bloc sélectionné</label>
              <label><input type="checkbox" data-assistant-setting="include_diagram"> Organigramme complet</label>
              <label><input type="checkbox" data-assistant-setting="include_code"> Code Arduino généré</label>
              <label><input type="checkbox" data-assistant-setting="include_libraries"> Bibliothèques utilisées</label>
              <label><input type="checkbox" data-assistant-setting="include_board"> Carte Arduino</label>
              <label><input type="checkbox" data-assistant-setting="include_port"> Port sélectionné</label>
              <label><input type="checkbox" data-assistant-setting="include_compile_errors"> Dernières erreurs de compilation</label>
              <label><input type="checkbox" data-assistant-setting="include_serial"> Derniers messages du moniteur série</label>
              <label><input type="checkbox" data-assistant-setting="include_app_settings"> Réglages de UNO Studio (lecture seule)</label>
            </fieldset>
            <fieldset class="v38-ai-context-fieldset"><legend>Comportement et voix</legend>
              <label><input type="checkbox" data-assistant-setting="debug"> Aide au diagnostic approfondi</label>
              <label><input type="checkbox" data-assistant-setting="voice_input"> Autoriser l’entrée vocale</label>
              <label><input type="checkbox" data-assistant-setting="read_responses"> Autoriser la lecture vocale</label>
              <label><input type="checkbox" data-assistant-setting="auto_read"> Lire automatiquement les réponses</label>
            </fieldset>
            <div class="v38-ai-test-row"><button type="button" data-mic-test>🎤 Tester le microphone</button><button type="button" data-voice-test>🔊 Tester la voix</button></div>
            <p class="uno-ai-security-note">Chaque profil conserve ses réglages séparément. Les options de contexte sont facultatives et peuvent inclure des informations techniques du projet dans la demande envoyée au fournisseur IA.</p>
          </section>
          <div class="uno-ai-test-result" id="uno-ai-test-result" aria-live="polite"></div>
        </div>
        <footer>
          <button type="button" data-add>＋ Ajouter une IA</button>
          <button type="button" data-add-model>＋ Ajouter un modèle</button>
          <button type="button" data-delete class="danger">Supprimer la clé API</button>
          <span class="spacer"></span>
          <button type="button" data-test>Tester la connexion</button>
          <button type="button" data-save class="primary">Enregistrer</button>
        </footer>
      </section>`;
    document.body.appendChild(overlay);

    const $d = (selector) => $(selector, overlay);
    let selected = current.id;
    let keyWasValidated = Boolean(current.valid && current.apiKey);
    let currentAssistant = getAssistantSettings(selected);
    let busyTest = false;

    function setTab(tab) {
      overlay.querySelectorAll('[data-tab]').forEach((button) => {
        const active = button.dataset.tab === tab;
        button.classList.toggle('active', active);
        button.setAttribute('aria-selected', String(active));
      });
      overlay.querySelectorAll('[data-panel]').forEach((panel) => {
        const active = panel.dataset.panel === tab;
        panel.hidden = !active;
        panel.classList.toggle('active', active);
      });
    }

    function refreshModelList(profile) {
      const options = [...(PROVIDERS[profile.provider]?.models || []), ...(profile.models || [])];
      const datalist = $d('#uno-ai-model-options');
      datalist.innerHTML = options.map((model) => {
        const id = typeof model === 'string' ? model : model.id;
        return id ? `<option value="${esc(id)}"></option>` : '';
      }).join('');
    }

    function collectProfile() {
      const providerId = $d('#uno-ai-provider').value;
      const base = PROVIDERS[providerId] || {};
      const old = profiles().find((p) => p.id === selected) || {};
      return {
        ...old,
        id: selected,
        name: $d('#uno-ai-name').value.trim() || base.label || 'Mon IA',
        provider: providerId,
        model: $d('#uno-ai-model').value.trim(),
        endpoint: $d('#uno-ai-endpoint').value.trim(),
        apiKey: $d('#uno-ai-key').value.trim(),
        valid: keyWasValidated,
        models: Array.isArray(old.models) ? old.models : []
      };
    }

    function collectAssistantSettings() {
      const result = {
        level: $d('#uno-ai-level').value,
        style: $d('#uno-ai-style').value
      };
      overlay.querySelectorAll('[data-assistant-setting]').forEach((input) => {
        result[input.dataset.assistantSetting] = input.checked;
      });
      return result;
    }

    function updateStatus() {
      const profile = collectProfile();
      const hasKey = Boolean(profile.apiKey);
      const valid = hasKey && keyWasValidated;
      const icon = $d('#uno-ai-valid-icon');
      const text = $d('#uno-ai-valid-text');
      icon.textContent = valid ? '✓' : (hasKey ? '!' : '○');
      icon.dataset.state = valid ? 'ok' : (hasKey ? 'pending' : 'empty');
      text.textContent = valid ? 'Clé API validée — IA fonctionnelle' : (hasKey ? 'Clé API présente mais non validée. Teste la connexion.' : 'Ajoute une clé API pour configurer cette IA.');
      $d('[data-test]').disabled = !hasKey || busyTest;
      $d('[data-delete]').textContent = selected in PROVIDERS ? 'Supprimer la clé API' : 'Supprimer l’IA';
      $d('[data-rename]').disabled = selected in PROVIDERS;
    }

    function updateProviderNote() {
      const providerId = $d('#uno-ai-provider').value;
      const info = PROVIDERS[providerId];
      $d('#uno-ai-provider-note').textContent = info
        ? `Modèle conseillé : ${info.model}. ${info.help}`
        : 'Saisis l’URL complète d’un endpoint compatible avec le format OpenAI Chat Completions.';
    }

    function loadProfile(id) {
      const profile = profiles().find((p) => p.id === id);
      if (!profile) return;
      selected = profile.id;
      keyWasValidated = Boolean(profile.valid && profile.apiKey);
      currentAssistant = getAssistantSettings(selected);
      $d('#uno-ai-settings-profile').value = selected;
      $d('#uno-ai-name').value = profile.name || '';
      $d('#uno-ai-provider').value = profile.provider || 'openai-compatible';
      // Les quatre profils intégrés gardent leur fournisseur d'origine.
      // Seuls les profils personnalisés peuvent changer de fournisseur.
      $d('#uno-ai-provider').disabled = Object.prototype.hasOwnProperty.call(PROVIDERS, profile.id);
      $d('#uno-ai-name').readOnly = Object.prototype.hasOwnProperty.call(PROVIDERS, profile.id);
      $d('#uno-ai-model').value = profile.model || '';
      $d('#uno-ai-endpoint').value = profile.endpoint || '';
      $d('#uno-ai-key').value = profile.apiKey || '';
      $d('#uno-ai-level').value = currentAssistant.level;
      $d('#uno-ai-style').value = currentAssistant.style;
      overlay.querySelectorAll('[data-assistant-setting]').forEach((input) => {
        input.checked = Boolean(currentAssistant[input.dataset.assistantSetting]);
      });
      refreshModelList(profile);
      updateProviderNote();
      updateStatus();
    }

    function saveCurrent(showMessage = true) {
      const cfg = collectProfile();
      if (!cfg.model || !cfg.endpoint) throw new Error('Le modèle et le point d’accès API sont obligatoires.');
      const all = profiles();
      const index = all.findIndex((profile) => profile.id === selected);
      if (index >= 0) all[index] = cfg;
      else all.push(cfg);
      if (!saveProfiles(all)) throw new Error('Impossible d’enregistrer le profil dans ce navigateur.');
      currentAssistant = collectAssistantSettings();
      if (!saveAssistantSettings(selected, currentAssistant)) throw new Error('Impossible d’enregistrer les options de l’assistant dans ce navigateur.');
      localStorage.setItem(ACTIVE, selected);
      panelProfileId = selected;
      refreshProfileSelect();
      if (showMessage) {
        const result = $d('#uno-ai-test-result');
        result.textContent = 'Profil et options enregistrés dans ce navigateur.';
        result.dataset.state = 'ok';
      }
      return cfg;
    }

    function saveBeforeSwitch() {
      try { saveCurrent(false); } catch (_) { /* un profil incomplet peut rester en cours d’édition */ }
    }

    $d('#uno-ai-settings-profile').addEventListener('change', (event) => {
      saveBeforeSwitch();
      loadProfile(event.target.value);
    });

    $d('#uno-ai-provider').addEventListener('change', () => {
      const providerId = $d('#uno-ai-provider').value;
      const preset = PROVIDERS[providerId];
      if (preset) {
        const previous = profiles().find((p) => p.id === selected) || {};
        if (!previous.endpoint || Object.values(PROVIDERS).some((item) => item.endpoint === previous.endpoint)) $d('#uno-ai-endpoint').value = preset.endpoint;
        if (!previous.model || Object.values(PROVIDERS).some((item) => item.model === previous.model)) $d('#uno-ai-model').value = preset.model;
      }
      keyWasValidated = false;
      updateProviderNote();
      updateStatus();
    });

    ['#uno-ai-key', '#uno-ai-model', '#uno-ai-endpoint'].forEach((selector) => {
      $d(selector).addEventListener('input', () => { keyWasValidated = false; updateStatus(); });
    });

    $d('[data-reveal]').addEventListener('click', () => {
      const input = $d('#uno-ai-key');
      const reveal = input.type === 'password';
      input.type = reveal ? 'text' : 'password';
      $d('[data-reveal]').textContent = reveal ? '◉' : '◎';
    });

    overlay.querySelectorAll('[data-tab]').forEach((tab) => tab.addEventListener('click', () => setTab(tab.dataset.tab)));

    $d('[data-rename]').addEventListener('click', () => {
      if (selected in PROVIDERS) return;
      const newName = prompt('Nouveau nom du profil IA :', $d('#uno-ai-name').value);
      if (newName === null) return;
      if (!newName.trim()) { alert('Le nom du profil ne peut pas être vide.'); return; }
      $d('#uno-ai-name').value = newName.trim();
      updateStatus();
    });

    $d('[data-add-model]').addEventListener('click', () => {
      const value = prompt('Identifiant du modèle API :', $d('#uno-ai-model').value);
      if (!value || !value.trim()) return;
      const profile = collectProfile();
      const models = Array.isArray(profile.models) ? profile.models.slice() : [];
      if (!models.some((item) => (typeof item === 'string' ? item : item.id) === value.trim())) models.push({ label: value.trim(), id: value.trim() });
      profile.models = models;
      const all = profiles();
      const index = all.findIndex((item) => item.id === selected);
      if (index >= 0) all[index] = profile;
      saveProfiles(all);
      $d('#uno-ai-model').value = value.trim();
      refreshModelList(profile);
      keyWasValidated = false;
      updateStatus();
    });

    $d('[data-add]').addEventListener('click', () => {
      const newName = prompt('Nom du nouveau profil IA :', 'Mon IA');
      if (newName === null || !newName.trim()) return;
      const providerId = prompt('Fournisseur : openai, gemini, claude, mistral ou openai-compatible', 'openai-compatible') || 'openai-compatible';
      const validProvider = PROVIDERS[providerId] ? providerId : 'openai-compatible';
      const preset = PROVIDERS[validProvider] || {};
      const id = 'custom-' + Date.now().toString(36);
      const all = profiles();
      all.push({ id, name: newName.trim(), provider: validProvider, model: preset.model || '', endpoint: preset.endpoint || '', apiKey: '', models: [], valid: false });
      saveProfiles(all);
      const option = document.createElement('option'); option.value = id; option.textContent = newName.trim();
      $d('#uno-ai-settings-profile').appendChild(option);
      loadProfile(id);
    });

    $d('[data-delete]').addEventListener('click', () => {
      if (selected in PROVIDERS) {
        if (!confirm(`Supprimer la clé API de ${$d('#uno-ai-name').value || selected} ?`)) return;
        $d('#uno-ai-key').value = '';
        keyWasValidated = false;
        updateStatus();
        return;
      }
      if (!confirm(`Supprimer le profil « ${$d('#uno-ai-name').value} » et son historique local ?`)) return;
      const all = profiles().filter((p) => p.id !== selected);
      saveProfiles(all);
      localStorage.removeItem(HISTORY_PREFIX + selected);
      localStorage.removeItem(SESSION_PREFIX + selected);
      localStorage.removeItem(ASSISTANT_SETTINGS_PREFIX + selected);
      if (!all.length) {
        const base = DEFAULTS.map((p) => ({ ...p }));
        saveProfiles(base);
        $d('#uno-ai-settings-profile').innerHTML = base.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
        loadProfile(base[0].id);
      } else {
        $d('#uno-ai-settings-profile').innerHTML = all.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
        loadProfile(all[0].id);
      }
    });

    $d('[data-test]').addEventListener('click', async () => {
      let cfg;
      try { cfg = saveCurrent(false); }
      catch (error) { $d('#uno-ai-test-result').textContent = error.message; $d('#uno-ai-test-result').dataset.state = 'error'; return; }
      const result = $d('#uno-ai-test-result');
      result.textContent = 'Test de connexion en cours…'; result.dataset.state = 'busy';
      busyTest = true; updateStatus();
      $d('[data-test]').textContent = 'Vérification…';
      try {
        const answer = await callProvider(cfg, [{ role: 'user', content: 'Réponds uniquement : Connexion UNO Studio réussie.' }], true);
        cfg.valid = true; keyWasValidated = true;
        const all = profiles(); const index = all.findIndex((p) => p.id === selected);
        if (index >= 0) all[index] = cfg;
        saveProfiles(all);
        result.textContent = `Connexion réussie : ${answer.slice(0, 160)}`; result.dataset.state = 'ok';
      } catch (error) {
        keyWasValidated = false;
        result.textContent = `Échec : ${error.message}`; result.dataset.state = 'error';
      } finally {
        busyTest = false; $d('[data-test]').textContent = 'Tester la connexion'; updateStatus();
      }
    });

    $d('[data-mic-test]').addEventListener('click', async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        stream.getTracks().forEach((track) => track.stop());
        $d('#uno-ai-test-result').textContent = 'Microphone accessible.';
        $d('#uno-ai-test-result').dataset.state = 'ok';
      } catch (error) {
        $d('#uno-ai-test-result').textContent = `Microphone indisponible : ${error.message || error.name}`;
        $d('#uno-ai-test-result').dataset.state = 'error';
      }
    });

    $d('[data-voice-test]').addEventListener('click', () => {
      if (!('speechSynthesis' in root)) { $d('#uno-ai-test-result').textContent = 'Synthèse vocale non disponible dans ce navigateur.'; return; }
      const utterance = new SpeechSynthesisUtterance('Ceci est un test de lecture vocale UNO Studio.');
      utterance.lang = 'fr-FR'; speechSynthesis.cancel(); speechSynthesis.speak(utterance);
      $d('#uno-ai-test-result').textContent = 'Lecture vocale lancée.'; $d('#uno-ai-test-result').dataset.state = 'ok';
    });

    $d('[data-save]').addEventListener('click', () => {
      try {
        const cfg = saveCurrent(true);
        refreshProfileSelect(); renderMessages(); syncContextChecks();
        $d('#uno-ai-settings-profile').value = cfg.id;
      } catch (error) {
        $d('#uno-ai-test-result').textContent = error.message;
        $d('#uno-ai-test-result').dataset.state = 'error';
      }
    });

    const close = () => {
      try { saveCurrent(false); } catch (_) {}
      overlay.remove();
      document.removeEventListener('keydown', keyHandler);
    };
    $d('[data-close]').addEventListener('click', close);
    overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
    const keyHandler = (e) => { if (e.key === 'Escape') close(); };
    document.addEventListener('keydown', keyHandler);
    loadProfile(selected);
    setTab('key');
  }

  function openPanel() { showPanel(true); }

  root.UnoAI = {
    openPanel,
    togglePanel,
    openSettings,
    explainSelected,
    analyzeProgram,
    applyProposal,
    ask: (prompt, context) => sendMessage(prompt, context),
    resetConversation: startNewDiscussion,
    openHistory,
    profiles: () => profiles().map(({ apiKey, ...p }) => p)
  };
})(window);
