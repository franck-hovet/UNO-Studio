/* UNO Studio Web — points de connexion vers les composants extérieurs.
 *
 * Aucune de ces fonctions n'est simulée : tant qu'un connecteur n'est pas enregistré,
 * l'interface affiche clairement qu'il manque et renvoie vers la documentation
 * (dossier connecteurs-exterieurs/).
 *
 * Contrat attendu par connecteur : voir connecteurs-exterieurs/<nom>/README.md
 *
 *   UnoConnectors.register('arduinoCli', {
 *     async compile({ code, board, libraries }) -> { ok, log, errors:[{line,message}] }
 *     async upload({ code, board, port, libraries }) -> { ok, log }
 *     async listBoards() -> [{ fqbn, name }]
 *   });
 *   UnoConnectors.register('serial', {
 *     async listPorts() -> [{ path, description }]
 *     async open({ path, baud }) ; async close() ; async write(text)
 *     onData(callback(text)) ; onClose(callback)
 *   });
 *   UnoConnectors.register('libraries', {
 *     async catalog() -> { libraries:[{ name, version, author, sentence, url, headers:[] }] }
 *     async installed() -> [...] ; async install(name) ; async remove(name)
 *   });
 *   UnoConnectors.register('ai', {
 *     async providers() -> [{ id, name, models:[...] }]
 *     async chat({ provider, model, messages, context, signal }) -> { text }
 *   });
 *   UnoConnectors.register('python', {            // fonctions de V33 qui exigent Python
 *     async call(functionName, args) -> any
 *   });
 */
(function (root) {
  'use strict';
  const impl = {};
  const INFO = {
    arduinoCli: { label: 'Arduino CLI (compilation / téléversement)', doc: 'connecteurs-exterieurs/arduino-cli/README.md' },
    serial: { label: 'Accès aux ports USB / moniteur série', doc: 'connecteurs-exterieurs/materiel-usb/README.md' },
    libraries: { label: 'Catalogue de bibliothèques Arduino', doc: 'connecteurs-exterieurs/bibliotheques-arduino/README.md' },
    ai: { label: 'Services IA (clés d’API, modèles)', doc: 'connecteurs-exterieurs/services-ia/README.md' },
    python: { label: 'Fonctions nécessitant Python', doc: 'connecteurs-exterieurs/modules-python/README.md' }
  };
  root.UnoConnectors = {
    INFO,
    register(name, api) { impl[name] = api; document.dispatchEvent(new CustomEvent('uno-connector', { detail: name })); },
    get(name) { return impl[name] || null; },
    has(name) { return !!impl[name]; },
    // Affiche l'absence du connecteur ; renvoie null si absent, l'API sinon.
    require(name, ui) {
      if (impl[name]) return impl[name];
      const i = INFO[name] || { label: name, doc: 'connecteurs-exterieurs/README.md' };
      if (ui) ui(i);
      return null;
    }
  };
})(window);
