# Diagrammes — chess

Schéma du fonctionnement des scripts et du lanceur. Les diagrammes sont en
[Mermaid](https://mermaid.js.org/) ; GitHub les affiche directement.

À retenir : deux choses indépendantes. Les **scripts** créent et remplissent les
notes à partir de Chess.com (diagrammes 1 et 2). Le **lanceur** sert seulement à
récupérer la dernière version du script avant de l'exécuter (diagramme 3) — c'est
un confort, pas le cœur.

## 1. Le cycle d'une partie (l'objectif)

Comment une note naît, reçoit les annotations à la main, puis est archivée avec le PGN.

```mermaid
sequenceDiagram
    autonumber
    actor Toi
    participant S as notes_differe.py
    participant API as api.chess.com
    participant N as Dossier Differe
    participant M as Markor
    Note over Toi,API: Avant / pendant la session
    Toi->>S: je lance le script
    S->>API: mes parties daily en cours ?
    API-->>S: liste des parties
    S->>N: crée 1 note par NOUVELLE partie, avec un bloc de champs par coup
    Toi->>M: je remplis les champs (son coup / mon coup)
    M->>N: les lignes sont enregistrées
    Note over Toi,N: La partie se termine
    Toi->>S: je relance le script
    S->>API: cette partie est finie ?
    API-->>S: PGN complet
    S->>N: ajoute le PGN à la fin + range dans Terminees
    Note over S,N: les annotations écrites restent intactes
```

## 2. Ce que décide le script

La logique de `notes_differe.py` : quand créer une note, quand l'archiver.

```mermaid
flowchart TD
    A([Lancer notes_differe]) --> B["Lire les parties en cours (API Chess.com)"]
    A --> C["Lire les notes déjà dans le dossier Differe"]
    B --> D{"Partie sans note existante ?"}
    D -- oui --> E["Créer une note : en-tête + 1 bloc de champs par coup"]
    D -- non --> F["Ne touche à rien"]
    C --> G{"Note dont la partie n'est plus en cours ?"}
    G -- oui --> H["Chercher le PGN dans les archives"]
    H --> I["Ajouter le PGN + ranger dans Terminees"]
    G -- non --> J["Laisser en place"]
```

## 3. Le lanceur (dépôt public, sans token)

Récupère la dernière version d'un script depuis le dépôt **public** avant de l'exécuter.

```mermaid
sequenceDiagram
    autonumber
    actor Toi
    participant L as lanceur.py
    participant G as GitHub (dépôt public)
    participant P as Dossier /py
    participant S as Script choisi
    Toi->>L: je lance, je tape 1 ou 2
    alt réseau disponible
        L->>G: GET raw.githubusercontent.com/SaPetit/chess/main/...
        G-->>L: code à jour (aucun token requis)
        L->>P: remplace la copie locale
    else pas de réseau
        L->>P: repli sur la copie locale
    end
    L->>S: exécute le script (runpy)
    Note over S: puis le cycle du diagramme 1 se déroule
```

Dépôt public = téléchargement **sans mot de passe ni token**, puisque le code
ne contient rien de sensible.

## 4. Où tout est rangé

Les endroits sur le téléphone, et les deux sources extérieures.

```mermaid
flowchart LR
    subgraph Phone["Ton téléphone"]
        direction TB
        PY["/py : lanceur + scripts"]
        DIF["/Documents/Differe : notes + Terminees"]
        DL["/Download : differe.pgn"]
    end
    GH[("GitHub public : SaPetit/chess")]
    API[("api.chess.com : API publique")]
    GH -. téléchargé par le lanceur (sans token) .-> PY
    PY -->|notes_differe| DIF
    PY -->|recuperer_differe| DL
    API -. lue par les scripts .-> PY
```

GitHub ne sert qu'à **distribuer le code**. Les notes et les PGN restent
**uniquement sur le téléphone**.
