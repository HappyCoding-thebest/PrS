# Dépannage

## `bash install.sh` indique que Termux est requis

Exécute le script dans Termux sous Android, pas dans un terminal Linux ou
Windows. Vérifie que la variable `PREFIX` contient le chemin Termux.

## Création de `.venv` ou installation pip en échec

Actualise les paquets Termux puis réessaie :

```sh
pkg update -y && pkg upgrade -y
pkg install -y python
cd ~/PrS && bash install.sh
```

Si l'espace disque est insuffisant, libère de l'espace avant de réinstaller.

## Mot de passe local oublié

Le mot de passe n'est pas récupérable à partir de son hachage. Sauvegarde les
listes de liens si tu en as besoin, puis supprime le seul fichier de configuration
locale pour relancer l'initialisation :

```sh
rm "$HOME/.local/share/constant/config.json"
```

Les liens et l'historique restent en place. Pour tout effacer, consulte
[SECURITE.md](SECURITE.md).

## Aucun lien disponible

Utilise `[05]` pour ajouter un lien ou importer un fichier texte. Vérifie que le
type choisi correspond : publication (par exemple `/p/.../`) ou profil (un
identifiant après le domaine).

## Le navigateur ne s'ouvre pas

Copie l'URL affichée et ouvre-la manuellement dans Instagram ou un navigateur.
Pour l'ouverture automatique dans Termux, installe l'application complémentaire
Termux:API depuis la même source que Termux, puis exécute `pkg install termux-api`
dans Termux. Android ouvrira Instagram si ses liens sont associés à l'application;
sinon, le navigateur sera utilisé.

## L'API répond `empty` pour une commande

Cela signifie qu'aucune commande n'est attribuable à `nature_with_eliza` sur ce
service pour le moment. Même si `/services` affiche des commandes ouvertes, elles
peuvent déjà être prises ou ne pas convenir à ce compte. Attends le délai indiqué
par CONSTANT (généralement 60 secondes) avant de réessayer; ne relance pas en
boucle.

## L'API répond `flood` pour une commande

PR.SOCIAL limite temporairement la demande. Attends le nombre de secondes
affiché par CONSTANT avant de réessayer. Cela peut être un délai après une
réponse `empty`, une limite de fréquence ou une commande déjà active sur ce
compte. Ne relance pas en boucle; une commande réservée expire au bout de
600 secondes.

## Mise à jour Git refusée

Vérifie la connexion, `git status` et la configuration du remote. Sauvegarde tes
modifications locales avant toute résolution de conflit. La mise à jour utilise
`--ff-only` et ne réécrit pas les commits locaux.

## OAuth ou actions automatiques indisponibles

C'est attendu : l'intégration OAuth Meta n'est pas fournie et CONSTANT
n'automatise pas les likes ni les abonnements. Consulte [COMPTES.md](COMPTES.md).
