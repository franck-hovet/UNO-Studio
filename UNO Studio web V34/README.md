# UNO Studio V34 — version Web

Conversion HTML / CSS / JavaScript de `V34_main.py` / `V33_main.py` (originaux non modifiés). Ouvrir `web/index.html` (ou publier `web/` sur GitHub Pages).

## Publier sur GitHub (méthode la plus simple : le même principe que votre APK)
1. Sur GitHub : **New repository** (par ex. `uno-studio-web`), vide.
2. **Add file → Upload files** : déposez le *contenu* du ZIP (dossiers `web/`, `connecteurs-exterieurs/`, `tests/`, `.github/`, `README.md`, `index.html`, `.gitignore`). Le dossier `.github/workflows/pages.yml` est le workflow de publication.
3. **Settings → Pages → Build and deployment → Source : GitHub Actions**.
4. Chaque envoi sur `main` (ou `web-conversion`) lance le workflow « Publier UNO Studio Web » ; l'adresse du site s'affiche dans l'onglet *Actions*, puis dans *Settings → Pages* : `https://<compte>.github.io/<dépôt>/`.
Sans le workflow : *Settings → Pages → Deploy from a branch → /(root)* fonctionne aussi (le fichier `index.html` de la racine redirige vers `web/`).
En ligne de commande : `git checkout -b web-conversion && git add . && git commit -m "UNO Studio Web V34" && git push -u origin web-conversion`.

Les fonctions qui exigent des composants extérieurs (compiler, téléverser, ports USB, bibliothèques Arduino, IA, Python) sont dans `connecteurs-exterieurs/` : chaque sous-dossier est un petit fichier à ajouter plus tard au dépôt, avec son mode d'emploi.

## Structure
`web/` (index.html, css/, js/, data/) · `connecteurs-exterieurs/` · `tests/` · `README.md`

## État de la conversion (V34)
**Visuel** : vraies icônes vectorielles SVG (les 69 icônes de V34 extraites de `_V24_ICONS`, couleurs de la barre du haut), logo officiel de V34 (PNG base64 extrait du programme), barre d'état avec Paramètres et plein écran, barres de défilement modernes, thèmes sombre / clair. Capturé avec Chromium puis comparé à une capture de la vraie fenêtre V34.

**Converti et fonctionnel**
- 62 blocs / 10 catégories (identiques V33 → V34) ; **génération du code Arduino** comparée au Python V34 : **664 scénarios sur 664 identiques**
- Organigramme complet (blocs, liaisons routées, OUI/NON, RÉPÉTER, sélection par cadre, Sélection / Déplacer, clic-clic, zoom, Adapter, Aligner, Dupliquer, Supprimer, menus clic droit, style de liaison)
- **Paramètres identiques à V34** : recherche, 11 rubriques, interrupteurs, boutons ⓘ avec les textes d'origine, Réinitialiser cette catégorie / Fermer / Appliquer / Confirmer, 21 raccourcis modifiables, test de la voix et du microphone (fonctionnent dans le navigateur)
- Projets : fichiers `.unostudio` (même JSON), projets locaux, enregistrement automatique, historique simplifié, annuler / rétablir, blocs personnalisés, plein écran (F11)

**Isolé dans `connecteurs-exterieurs/`** (interface conservée, rien de simulé) : compiler / téléverser / PERSO, ports USB et moniteur série, traceur série (V34SerialDialog), bibliothèques Arduino, assistant IA, fonctions Python.

**Restant à convertir (non fait)**
- Schéma électronique + simulateur de V34 (`V34SchematicDialog`, traducteur C++ → simulation) : le bouton ⚡ est en place mais affiche « pas encore converti »
- Chat de l'assistant IA (interface, profils, rendu Markdown V34, historique) ; fenêtre « Paramètres de l'assistant IA »
- Surbrillance code ↔ blocs, gestionnaire de bibliothèques, outils développeur, partage de projet, écran de démarrage animé, guide d'aide détaillé
- Historique des programmes : version simplifiée

**Non vérifié** : le rendu a été contrôlé dans Chromium (QtWebEngine) sur Linux ; à tester dans votre Chrome / Edge sous Windows (polices Segoe UI).

## Tests
`tests/make_scenarios.py` → `run_py.py` (nécessite PySide6 et `V33_main.py`) → `run_js.js` ; comparer `py_out.json` / `js_out.json`. `tests/smoke-jsdom.js` : test de fumée.
