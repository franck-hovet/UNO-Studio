/* UNO Studio Web — Assistant IA et profils (conversion du fonctionnement V37).
 * Les clés API restent dans localStorage du navigateur et ne sont jamais envoyées à Firebase.
 */
(function (root) {
  'use strict';

  const STORAGE = 'uno.ai.web.profiles.v1';
  const ACTIVE = 'uno.ai.web.active.v1';
  const CONTEXT = 'uno.ai.web.context.v1';
  const HISTORY_PREFIX = 'uno.ai.web.history.v1.';
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const PROVIDERS = {
    openai: {
      label: 'OpenAI', endpoint: 'https://api.openai.com/v1/responses', model: 'gpt-6.3-astra',
      help: 'Clé API OpenAI : https://platform.openai.com/api-keys'
    },
    gemini: {
      label: 'Gemini', endpoint: 'https://generativelanguage.googleapis.com/v1beta/interactions', model: 'gemini-3.8-flash',
      help: 'Clé API Google AI : https://aistudio.google.com/apikey'
    },
    claude: {
      label: 'Claude', endpoint: 'https://api.anthropic.com/v1/messages', model: 'claude-sonnet-5-6',
      help: 'Clé API Claude : https://console.anthropic.com/settings/keys'
    },
    mistral: {
      label: 'Mistral AI', endpoint: 'https://api.mistral.ai/v1/chat/completions', model: 'mistral-small-latest',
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
      const oldClaudeModels = ['claude-sonnet-5', 'claude-sonnet-5-5'];
      const migrated = base.id === 'claude' && oldClaudeModels.includes(saved.model)
        ? { ...saved, model: 'claude-sonnet-5-6' }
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
  function getContextOptions() { return Object.assign({ project: true, selected: true, code: true }, readJSON(CONTEXT, {})); }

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
        out.push(`PROJET : ${data.project || 'Sans nom'}\nBlocs : ${(data.nodes || []).length}\nLiaisons : ${(data.connections || []).length}\nBlocs utilisés : ${(data.nodes || []).map((n) => n.title || n.kind).join(', ') || 'aucun'}`);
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
    const catalog = root.UNO_BLOCKS?.CATS;
    if (catalog) {
      const kinds = Object.entries(catalog).flatMap(([category, items]) =>
        (items || []).map((item) => `${item[1]} (${category})`)
      );
      if (kinds.length) out.push('TYPES DE BLOCS WEB DISPONIBLES :\n' + kinds.join(', '));
    }
    out.push('FORMAT DE PROPOSITION : n’invente pas les titres existants ; utilise les titres exacts du contexte. Toute proposition est présentée avant application.');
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
      box.innerHTML = `<div class="uno-ai-empty"><strong>Bonjour, je suis l’assistant UNO Studio.</strong>Je peux expliquer un bloc, analyser ton organigramme, t’aider à corriger le code Arduino ou répondre à tes questions.<br><br>Configure une clé API dans ⚙ Paramètres pour commencer.</div>`;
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
        <header class="uno-ai-head">
          <button type="button" class="sq lg" id="uno-ai-back" title="Revenir aux propriétés">←</button>
          <div class="panel-title right">✦ <span>ASSISTANT IA</span></div>
          <select class="uno-ai-profile" id="uno-ai-profile" aria-label="Profil IA"></select>
          <button type="button" class="sq" id="uno-ai-new" title="Nouvelle discussion">＋</button>
          <button type="button" class="sq" id="uno-ai-settings" title="Paramètres IA">⚙</button>
        </header>
        <div class="uno-ai-toolbar">
          <button type="button" data-uno-ai-quick="selected">Expliquer le bloc sélectionné</button>
          <button type="button" data-uno-ai-quick="program">Analyser le programme</button>
        </div>
        <div class="uno-ai-context">
          <label><input type="checkbox" data-uno-ai-context="project" checked> Projet</label>
          <label><input type="checkbox" data-uno-ai-context="selected" checked> Bloc sélectionné</label>
          <label><input type="checkbox" data-uno-ai-context="code" checked> Code Arduino</label>
        </div>
        <div class="uno-ai-messages" id="uno-ai-messages"></div>
        <div class="uno-ai-typing" id="uno-ai-typing" hidden><i></i><i></i><i></i><span>Réponse en cours…</span></div>
        <div class="uno-ai-compose">
          <textarea id="uno-ai-input" rows="3" placeholder="Pose ta question à l’assistant…"></textarea>
          <button type="button" class="primary" id="uno-ai-send">Envoyer</button>
        </div>
        <div class="uno-ai-footnote">Les clés API sont conservées uniquement dans ce navigateur, pas dans ton compte Google. Les appels directs dépendent des autorisations CORS du fournisseur.</div>
      </section>`;
    mounted = true;
    const select = $('#uno-ai-profile');
    refreshProfileSelect();
    select.addEventListener('change', () => {
      panelProfileId = select.value;
      localStorage.setItem(ACTIVE, panelProfileId);
      renderMessages();
    });
    $('#uno-ai-back').addEventListener('click', () => {
      $('#right-ai').hidden = true;
      $('#right-info').hidden = false;
      document.body.classList.remove('mobile-right-open');
    });
    $('#uno-ai-new').addEventListener('click', () => {
      if (panelProfileId) putHistory(panelProfileId, []);
      renderMessages();
      $('#uno-ai-input')?.focus();
    });
    $('#uno-ai-settings').addEventListener('click', openSettings);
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
      const b = e.target.closest('[data-uno-ai-quick]');
      if (!b) return;
      if (b.dataset.unoAiQuick === 'selected') explainSelected();
      else analyzeProgram();
    });
    host.addEventListener('change', (e) => {
      const key = e.target.dataset.unoAiContext;
      if (!key) return;
      const options = getContextOptions();
      options[key] = e.target.checked;
      writeJSON(CONTEXT, options);
    });
    renderMessages();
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
      <section class="uno-feature-dialog uno-ai-settings-dialog" role="dialog" aria-modal="true" aria-label="Paramètres de l'assistant IA">
        <header><h2>Paramètres de l’assistant IA</h2><button type="button" class="sq" data-close aria-label="Fermer">×</button></header>
        <div class="uno-feature-dialog-body">
          <label>Profil<select id="uno-ai-settings-profile">${list.map((p) => `<option value="${esc(p.id)}" ${p.id === current.id ? 'selected' : ''}>${esc(p.name)}</option>`).join('')}</select></label>
          <div class="uno-ai-settings-grid">
            <label>Nom du profil<input id="uno-ai-name" maxlength="50" value="${esc(current.name)}"></label>
            <label>Fournisseur<select id="uno-ai-provider">
              ${Object.entries(PROVIDERS).map(([id,p]) => `<option value="${id}" ${current.provider === id ? 'selected' : ''}>${esc(p.label)}</option>`).join('')}
              <option value="openai-compatible" ${current.provider === 'openai-compatible' ? 'selected' : ''}>Autre (compatible OpenAI)</option>
            </select></label>
            <label>Modèle<input id="uno-ai-model" value="${esc(current.model)}" placeholder="Nom exact du modèle"></label>
            <label>Point d’accès API<input id="uno-ai-endpoint" value="${esc(current.endpoint)}" spellcheck="false"></label>
            <label class="wide">Clé API<input id="uno-ai-key" type="password" autocomplete="off" value="${esc(current.apiKey)}" placeholder="Colle ta clé API ici"></label>
          </div>
          <p class="uno-ai-security-note">La clé est enregistrée uniquement dans le stockage local de ce navigateur. Elle n’est pas envoyée à Firebase ni intégrée au site public. Sur un autre appareil, configure ta clé séparément. Toute personne ayant accès à ce navigateur peut potentiellement la retrouver.</p>
          <p class="uno-ai-provider-note" id="uno-ai-provider-note"></p>
          <div class="uno-ai-test-result" id="uno-ai-test-result" aria-live="polite"></div>
        </div>
        <footer>
          <button type="button" data-add>＋ Ajouter une IA</button>
          <button type="button" data-delete class="danger">Supprimer ce profil</button>
          <span class="spacer"></span>
          <button type="button" data-test>Tester la connexion</button>
          <button type="button" data-save class="primary">Enregistrer</button>
        </footer>
      </section>`;
    document.body.appendChild(overlay);

    const $d = (s) => $(s, overlay);
    let selected = current.id;
    function loadProfile(id) {
      const p = profiles().find((x) => x.id === id);
      if (!p) return;
      selected = p.id;
      $d('#uno-ai-name').value = p.name || '';
      $d('#uno-ai-provider').value = p.provider;
      $d('#uno-ai-model').value = p.model || '';
      $d('#uno-ai-endpoint').value = p.endpoint || '';
      $d('#uno-ai-key').value = p.apiKey || '';
      updateProviderNote();
    }
    function updateProviderNote() {
      const type = $d('#uno-ai-provider').value;
      const info = PROVIDERS[type];
      $d('#uno-ai-provider-note').textContent = info ? `Modèle conseillé : ${info.model}. ${info.help}` : 'Endpoint compatible avec le format OpenAI Chat Completions.';
    }
    function collect() {
      const providerId = $d('#uno-ai-provider').value;
      const base = PROVIDERS[providerId] || {};
      return {
        id: selected,
        name: $d('#uno-ai-name').value.trim() || base.label || 'Mon IA',
        provider: providerId,
        model: $d('#uno-ai-model').value.trim(),
        endpoint: $d('#uno-ai-endpoint').value.trim(),
        apiKey: $d('#uno-ai-key').value.trim()
      };
    }
    function saveCurrent() {
      const cfg = collect();
      if (!cfg.model || !cfg.endpoint) throw new Error('Le modèle et le point d’accès API sont obligatoires.');
      const all = profiles();
      const index = all.findIndex((p) => p.id === selected);
      if (index >= 0) all[index] = cfg;
      else all.push(cfg);
      if (!saveProfiles(all)) throw new Error('Impossible d’enregistrer les paramètres dans ce navigateur (stockage indisponible).');
      localStorage.setItem(ACTIVE, selected);
      panelProfileId = selected;
      refreshProfileSelect();
      const msg = $d('#uno-ai-test-result');
      msg.textContent = 'Profil enregistré dans ce navigateur.';
      msg.dataset.state = 'ok';
      return cfg;
    }
    $d('#uno-ai-settings-profile').addEventListener('change', (e) => {
      const cfg = collect();
      const all = profiles();
      const i = all.findIndex((p) => p.id === selected);
      if (i >= 0) all[i] = cfg;
      saveProfiles(all);
      loadProfile(e.target.value);
    });
    $d('#uno-ai-provider').addEventListener('change', (e) => {
      const p = PROVIDERS[e.target.value];
      if (p && (!$d('#uno-ai-endpoint').value || Object.values(PROVIDERS).some((x) => x.endpoint === $d('#uno-ai-endpoint').value))) $d('#uno-ai-endpoint').value = p.endpoint;
      if (p && (!$d('#uno-ai-model').value || Object.values(PROVIDERS).some((x) => x.model === $d('#uno-ai-model').value))) $d('#uno-ai-model').value = p.model;
      updateProviderNote();
    });
    $d('[data-save]').addEventListener('click', () => {
      try { saveCurrent(); refreshProfileSelect(); renderMessages(); }
      catch (error) { $d('#uno-ai-test-result').textContent = error.message; $d('#uno-ai-test-result').dataset.state = 'error'; }
    });
    $d('[data-test]').addEventListener('click', async () => {
      let cfg;
      try { cfg = saveCurrent(); }
      catch (error) { $d('#uno-ai-test-result').textContent = error.message; $d('#uno-ai-test-result').dataset.state = 'error'; return; }
      const result = $d('#uno-ai-test-result');
      result.textContent = 'Test de connexion en cours…'; result.dataset.state = 'busy';
      $d('[data-test]').disabled = true;
      try {
        const answer = await callProvider(cfg, [{ role: 'user', content: 'Réponds uniquement : Connexion UNO Studio réussie.' }], true);
        result.textContent = `Connexion réussie : ${answer.slice(0, 180)}`;
        result.dataset.state = 'ok';
      } catch (error) {
        result.textContent = `Échec : ${error.message}`;
        result.dataset.state = 'error';
      } finally { $d('[data-test]').disabled = false; }
    });
    $d('[data-add]').addEventListener('click', () => {
      const all = profiles();
      const id = 'custom-' + Date.now().toString(36);
      all.push({ id, name: 'Nouvelle IA', provider: 'openai-compatible', model: '', endpoint: '', apiKey: '' });
      saveProfiles(all);
      const option = document.createElement('option'); option.value = id; option.textContent = 'Nouvelle IA';
      $d('#uno-ai-settings-profile').appendChild(option);
      $d('#uno-ai-settings-profile').value = id;
      loadProfile(id);
    });
    $d('[data-delete]').addEventListener('click', () => {
      if (PROVIDERS[selected]) { $d('#uno-ai-test-result').textContent = 'Les quatre profils intégrés ne peuvent pas être supprimés. Tu peux simplement vider leur clé API.'; $d('#uno-ai-test-result').dataset.state = 'error'; return; }
      if (!confirm('Supprimer ce profil IA et son historique local ?')) return;
      const all = profiles().filter((p) => p.id !== selected);
      saveProfiles(all);
      localStorage.removeItem(HISTORY_PREFIX + selected);
      selected = all[0].id;
      $d('#uno-ai-settings-profile').innerHTML = all.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
      $d('#uno-ai-settings-profile').value = selected;
      loadProfile(selected);
    });
    const close = () => overlay.remove();
    $d('[data-close]').addEventListener('click', close);
    overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
    const keyHandler = (e) => { if (e.key === 'Escape') { close(); document.removeEventListener('keydown', keyHandler); } };
    document.addEventListener('keydown', keyHandler);
    updateProviderNote();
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
    resetConversation: () => { const id = panelProfileId || activeId(); putHistory(id, []); renderMessages(); },
    profiles: () => profiles().map(({ apiKey, ...p }) => p)
  };
})(window);
