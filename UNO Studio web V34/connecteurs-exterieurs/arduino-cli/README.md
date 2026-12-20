# Connecteur `arduinoCli`
**Composants à ajouter** : [Arduino CLI](https://arduino.github.io/arduino-cli/), les cœurs de cartes (`arduino-cli core install arduino:avr`), et un service local (HTTP sur `127.0.0.1`) qui exécute le CLI — un navigateur ne peut pas lancer de programme.

## Contrat
```js
UnoConnectors.register('arduinoCli', {
  async compile({ code, board, libraries }) { /* -> { ok, log, errors:[{line,message}] } */ },
  async upload({ code, board, port, libraries }) { /* -> { ok, log } */ },
  async listBoards() { /* -> [{ fqbn, name }] */ }
});
```
## Points d'appel dans la version web
`web/js/app.js` : `compile()`, `upload()`, bouton PERSO. Le code envoyé est celui du panneau « Code Arduino généré ». `blockLibraries()` donne les bibliothèques déduites des blocs (Servo, MFRC522, IRremote…).
## Correspondance V33
`Main.compile`, `Main.upload`, `Main.perso`, `_run_cli`, `_v23_install_arduino_cli` dans `V33_main.py`.
