# Connecteur `serial`
**Composant à ajouter** : un pont série (service local, ou implémentation basée sur l'API Web Serial de Chrome/Edge — à écrire).
```js
UnoConnectors.register('serial', {
  async listPorts() { /* -> [{ path, description }] */ },
  async open({ path, baud }) {}, async close() {}, async write(text) {},
  onData(cb) {}, onClose(cb) {}
});
```
Points d'appel : bouton Connecter, liste « Port », Moniteur série, champ « Envoyer un message… ». Correspond à `toggle_serial`, `send_serial`, `V22SerialDialog`, `V22SerialPlotter` (traceur) de V33.
