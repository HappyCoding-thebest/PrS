# Utilisation du menu

- `[01] Ajouter un compte Instagram` : ajoute un identifiant local non connecté.
- `[02] Afficher mes comptes` : montre les profils et leur état réel.
- `[03] Choisir un compte actif` : sélectionne un profil local.
- `[04] Supprimer un compte` : demande confirmation avant le retrait.
- `[05] Importer des liens Instagram` : ajoute une URL ou importe un fichier.
- `[06] Consulter les liens enregistrés` : affiche et retire les liens.
- `[07] Obtenir des liens de démonstration` : présente des URL `.invalid`
  explicitement fictives.
- `[08] Ouvrir les publications à aimer` : choisit une publication enregistrée,
  demande confirmation avant d'ouvrir le navigateur, puis demande si l'utilisateur
  a réalisé manuellement l'action. CONSTANT ne clique pas sur « J'aime ».
- `[09] Ouvrir les profils à suivre` : même principe pour un profil; tout
  abonnement éventuel reste manuel.
- `[10] Démarrer une simulation d'actions` : affiche une progression et un résumé
  d'éléments traités, ignorés et d'erreurs simulées. Aucune action réelle.
- `[11] Consulter l'historique` : affiche les derniers événements et propose un
  export CSV ou JSON local.
- `[12] Paramètres` : règle les animations ou change le mot de passe local.
- `[13] Mettre à jour CONSTANT` : lance `git pull --ff-only` après confirmation.
- `[14] Aide et documentation` : rappelle le fonctionnement et l'emplacement des
  guides.
- `[15] Tâche manuelle PR.SOCIAL` : vérifie les services et le compte lié, puis
  peut réserver une commande Instagram « J’aime » pour `nature_with_eliza`.
  L’action doit être effectuée manuellement dans Instagram avant confirmation;
  sinon, la commande est libérée. CONSTANT ne clique pas et ne déclare jamais
  automatiquement une action.
- `[00] Se déconnecter ou quitter` : ferme la session locale.

Avant toute requête PR.SOCIAL, CONSTANT demande la clé API dans une invite
masquée. Elle n'est ni affichée ni enregistrée. Une commande réservée expire
après 600 secondes; utilise l'option proposée pour la libérer si tu ne réalises
pas l'action.
