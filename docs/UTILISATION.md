# Utilisation du menu

- `[01] Ajouter un compte Instagram` : ajoute un identifiant local non connecté.
- `[02] Afficher mes comptes` : montre les profils et leur état réel.
- `[03] Choisir un compte actif` : sélectionne un profil local.
- `[04] Supprimer un compte` : demande confirmation avant le retrait.
- `[05] Importer des liens Instagram` : ajoute une URL ou importe un fichier.
- `[06] Consulter les liens enregistrés` : affiche et retire les liens.
- `[07] Ouvrir les publications à aimer` : choisit une publication enregistrée,
  demande confirmation avant d'ouvrir le navigateur, puis demande si l'utilisateur
  a réalisé manuellement l'action. CONSTANT ne clique pas sur « J'aime ».
- `[08] Ouvrir les profils à suivre` : même principe pour un profil; tout
  abonnement éventuel reste manuel.
- `[09] Consulter l'historique` : affiche les derniers événements et propose un
  export CSV ou JSON local.
- `[10] Paramètres` : règle les animations ou change le mot de passe local.
- `[11] Mettre à jour CONSTANT` : lance `git pull --ff-only` après confirmation.
- `[12] Aide et documentation` : rappelle le fonctionnement et l'emplacement des
  guides.
- `[13] Tâche manuelle PR.SOCIAL` : vérifie les services et le compte lié, puis
  peut réserver les services Instagram « J’aime » et « Suivre » pour
  `nature_with_eliza`. Le compte doit d’abord confirmer son premier J’aime;
  Follow sera proposé lorsque PR.SOCIAL confirmera le compte. CONSTANT affiche
  et ouvre le lien; l’action doit être effectuée manuellement,
  puis confirmée dans Termux. Après 10 secondes, l’application demande à
  PR.SOCIAL l’état de la commande. Si l’API répond `on_check`, la vérification
  continue côté PR.SOCIAL et aucune autre commande n’est prise. Si l’action
  n’a pas été faite, la commande est libérée.
- `[00] Se déconnecter ou quitter` : ferme la session locale.

Avant toute requête PR.SOCIAL, CONSTANT demande la clé API dans une invite
masquée. Elle n'est ni affichée ni enregistrée. Une commande réservée expire
après 600 secondes; utilise l'option proposée pour la libérer si tu ne réalises
pas l'action.

Pour ouvrir automatiquement un lien Android depuis Termux, installe
Termux:API; sinon, CONSTANT affiche le lien à copier dans le navigateur.
