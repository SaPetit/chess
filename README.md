# chess

Scripts Python (bibliothèque standard uniquement) pour suivre mes parties
**différées** (daily) sur Chess.com, pensés pour **Pydroid 3** sur Android.
Pseudo utilisé : `lohyso`.

Dépôt **public** volontairement : il ne contient que du code et un pseudo
Chess.com public, aucune donnée sensible. C'est ce qui permet au lanceur de
télécharger les scripts **sans token**.

## Les scripts

- **`notes_differe.py`** — une note texte (format Markor) par partie :
  - crée une note par nouvelle partie en cours (adversaire, couleur, ouverture),
    avec un bloc de champs à remplir pour chaque coup (routines F/G), l'ordre des
    demi-coups suivant la couleur jouée ;
  - à la fin d'une partie, ajoute son PGN complet et range la note dans `Terminees` ;
  - n'écrase jamais les lignes écrites à la main.
  - Dossier des notes : `/storage/emulated/0/Documents/Differe`
- **`recuperer_differe.py`** — exporte toutes les parties différées terminées
  dans un seul fichier `differe.pgn` (pour analyse dans un autre logiciel).
  - Dossier de sortie : `/storage/emulated/0/Download`

Les deux interrogent l'API publique de Chess.com (`https://api.chess.com/pub/...`),
qui exige un User-Agent (déjà présent dans les scripts).

## Lanceur avec mise à jour automatique

`lanceur.py` évite de recopier les scripts à la main : il télécharge la dernière
version depuis ce dépôt, puis exécute le script choisi via un petit menu. Sans
réseau, il lance simplement la copie locale.

**À faire une seule fois :**

1. Copier `lanceur.py` dans `/storage/emulated/0/py/`.
2. L'ouvrir dans Pydroid 3 et le lancer : taper `1` (notes) ou `2` (export PGN).

Comme le dépôt est public, **aucun token n'est nécessaire** : le lanceur
télécharge via `https://raw.githubusercontent.com/SaPetit/chess/main/…`.

## Réglages

- `PSEUDO` en haut de chaque script (en minuscules).
- `NB_COUPS` dans `notes_differe.py` : nombre de coups pré-remplis par note (40).
- `DEPUIS` dans `recuperer_differe.py` : premier mois récupéré (`"AAAA/MM"`, ou `""`).

## Compatibilité

Python 3 (Pydroid), bibliothèque standard uniquement — pas de `pip`.
Les scripts passent `python -m py_compile`.

Schéma de fonctionnement : voir [`DIAGRAMMES.md`](DIAGRAMMES.md).
