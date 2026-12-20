# Connecteurs extérieurs

Ces fonctions de UNO Studio V33 ne peuvent pas tourner dans un navigateur seul. Dans la version web, **leur emplacement et leur interface sont conservés** (boutons Compiler, Téléverser, PERSO, Port, Moniteur série, Bibliothèques, Assistant IA), mais **rien n'est simulé** : tant qu'un connecteur n'est pas branché, une fenêtre indique ce qui manque.

Brancher un connecteur = charger un script qui appelle `UnoConnectors.register(nom, api)` (voir `web/js/connectors.js` pour les contrats).

| Dossier | Nom | Remplace dans V33 | Composant à ajouter |
|---|---|---|---|
| arduino-cli/ | `arduinoCli` | `compile`, `upload`, `perso`, `_find_arduino_cli`, installation du CLI | Arduino CLI + petit service local |
| materiel-usb/ | `serial` | `toggle_serial`, `send_serial`, `refresh_ports`, moniteur / traceur série | Pont série (service local ou Web Serial) |
| bibliotheques-arduino/ | `libraries` | `V22LibraryManagerDialog`, `_v24_scan_libraries` | Catalogue JSON + Arduino CLI |
| services-ia/ | `ai` | `AIPanel` (appels API, clés chiffrées v23_encrypt) | Passerelle sécurisée (clés côté serveur) |
| modules-python/ | `python` | tout ce qui exige Python / PySide6 | Module extérieur |

Chaque dossier contient un `README.md` avec le contrat d'interface et la marche à suivre.
