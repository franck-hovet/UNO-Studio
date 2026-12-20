/* Textes d'aide (boutons ⓘ) et raccourcis exacts extraits de V34_main.py. Copie de data/v34-spec.json. */
window.UNO_SPEC = {
 "shortcuts": [
  [
   "new",
   "Nouveau projet",
   "Ctrl+N"
  ],
  [
   "open",
   "Ouvrir un projet",
   "Ctrl+O"
  ],
  [
   "save",
   "Enregistrer",
   "Ctrl+S"
  ],
  [
   "saveas",
   "Enregistrer sous…",
   "Ctrl+Shift+S"
  ],
  [
   "undo",
   "Annuler",
   "Ctrl+Z"
  ],
  [
   "redo",
   "Rétablir",
   "Ctrl+Y"
  ],
  [
   "redo2",
   "Rétablir (touche alternative)",
   "Ctrl+Shift+Z"
  ],
  [
   "compile",
   "Compiler / vérifier le programme",
   "F5"
  ],
  [
   "upload",
   "Téléverser sur la carte",
   "Ctrl+U"
  ],
  [
   "panel",
   "Afficher / masquer le panneau de droite",
   "Ctrl+B"
  ],
  [
   "guide",
   "Ouvrir l’aide",
   "F1"
  ],
  [
   "find",
   "Rechercher un bloc",
   "Ctrl+F"
  ],
  [
   "fit",
   "Adapter la vue au logigramme",
   "Ctrl+0"
  ],
  [
   "selall",
   "Sélectionner tous les blocs",
   "Ctrl+Shift+A"
  ],
  [
   "dup",
   "Dupliquer la sélection",
   "Ctrl+D"
  ],
  [
   "align",
   "Aligner les blocs sélectionnés",
   "Ctrl+L"
  ],
  [
   "copycode",
   "Copier le code Arduino généré",
   "Ctrl+Shift+C"
  ],
  [
   "ai",
   "Ouvrir / fermer l’assistant IA",
   "Ctrl+I"
  ],
  [
   "ainew",
   "Nouvelle discussion avec l’IA",
   "Ctrl+Shift+N"
  ],
  [
   "fullscreen",
   "Plein écran (sans barre Windows)",
   "F11"
  ],
  [
   "schematic",
   "Schéma électronique : ouvrir le générateur",
   "Ctrl+Shift+E"
  ]
 ],
 "info": {
  "Profils IA": "Chaque profil possède sa propre clé API, son modèle, son nom, son historique et ses réglages de contexte.",
  "Auto-modification par l’IA": "Désactivé par défaut. Si vous l’activez, les propositions de l’IA (ajouter, déplacer, relier, modifier ou supprimer des blocs) sont appliquées automatiquement, sans cliquer sur « Appliquer ». Vous pouvez toujours annuler avec Ctrl+Z.",
  "Minuteur d’erreur IA": "Quand une IA répond « trop de demandes » avec un délai, un minuteur s’affiche dans toutes les discussions de cette IA. À la fin, UNO Studio vous propose de réessayer le message qui a échoué.",
  "Ouvrir le dernier projet": "Recharge le dernier projet enregistré au démarrage lorsque son fichier existe encore.",
  "Confirmation de suppression": "Affiche une demande de confirmation avant les suppressions importantes.",
  "Enregistrement automatique": "Enregistre régulièrement le projet en cours sans rien demander. Un projet jamais enregistré est créé dans donnees/projets ; sinon son fichier est mis à jour. À la fermeture, les dernières modifications sont aussi enregistrées.",
  "Plein écran au démarrage": "Ouvre UNO Studio en plein écran, sans la barre des tâches Windows. F11 ou le bouton en bas à droite permet de revenir à la fenêtre normale.",
  "Mode d’affichage": "Sombre : fond sombre et texte clair. Clair : fond clair et texte sombre. Système : suit le mode choisi dans Windows.",
  "Couleur d’accent": "Couleur utilisée pour les actions principales et la mise en évidence.",
  "Grille": "Affiche ou masque la grille de fond derrière les blocs.",
  "Cadre des blocs répétés": "Garde en permanence le rectangle transparent autour des blocs répétés par chaque bloc RÉPÉTER, pour voir d’un coup d’œil ce qui est répété. Sinon il n’apparaît que lorsque le bloc RÉPÉTER est sélectionné.",
  "Recentrer l’organigramme": "Replace la vue pour montrer tous les blocs du projet.",
  "Schéma électronique": "Électricien : schéma technique avec symboles normalisés. Visuel : composants dessinés comme dans la réalité, pour débuter.",
  "Ports Arduino": "Actualise les ports COM disponibles pour connecter une carte.",
  "Arduino CLI": "Programme utilisé pour compiler et téléverser les programmes Arduino.",
  "Compiler": "Génère puis compile le code Arduino du projet.",
  "Téléverser": "Envoie le programme compilé vers la carte et le port sélectionné.",
  "Mesures CSV": "Dossier où sont proposés par défaut les enregistrements CSV du moniteur série.",
  "Capteurs mémorisés": "Le moniteur série retient le nom, la couleur et les seuils d’alerte de chaque capteur. Ce bouton efface cette mémoire.",
  "Choix du compilateur": "Si plusieurs Arduino CLI sont présents sur votre ordinateur, choisissez ici celui qui sera utilisé pour Compiler et Téléverser. Automatique utilise la détection standard.",
  "Entrée vocale": "Autorise le microphone et la reconnaissance vocale native de Windows.",
  "Lecture vocale": "Active le bouton haut-parleur sur les réponses de l’assistant.",
  "Lecture automatique": "Lance la lecture vocale dès qu’une réponse est terminée.",
  "Vitesse de lecture": "Règle la vitesse de la synthèse vocale Windows. 1,00× est la vitesse normale.",
  "Envoi automatique": "Activé : dès que vous avez fini de parler, le message est envoyé à l’IA. Désactivé : le texte est placé dans la zone de saisie pour être relu avant l’envoi.",
  "Données locales": "Contient les profils IA, préférences, historiques et autres données de UNO Studio.",
  "Mode développeur": "Outils techniques destinés au diagnostic et au développement de UNO Studio.",
  "Journal des erreurs": "Conserve les exceptions, messages Qt et erreurs traitées par UNO Studio, y compris certaines erreurs vocales et IA."
 }
};
