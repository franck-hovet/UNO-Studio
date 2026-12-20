# Connecteur `ai`
Les clés d'API ne doivent **jamais** être placées dans une page GitHub Pages. Prévoir une passerelle (serveur) qui garde les clés et relaie les requêtes.
```js
UnoConnectors.register('ai', {
  async providers() { /* -> [{ id, name, models:[…] }] */ },
  async chat({ provider, model, messages, context, signal }) { /* -> { text } */ }
});
```
`context` = code généré + bloc sélectionné (voir `_aipanel_build_context_v25` dans V33). L'interface (volet droit ✦, Ctrl+I) est en place ; l'historique de discussions, la voix et les pièces jointes restent à convertir.
