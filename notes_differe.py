# notes_differe.py
# Prépare les notes de parties DIFFÉRÉES pour Markor (fichiers texte).
#  1. Crée une note par nouvelle partie différée en cours.
#  2. Quand une partie est terminée : ajoute le PGN complet à la fin de sa note
#     et la range dans le sous-dossier « Terminees ».
#  3. Crée la note-mémo des routines F et G si elle n'existe pas.
# Fonctionne avec Pydroid, sans module à installer. À lancer quand tu veux
# (par exemple avant une session de jeu) : il ne touche jamais aux lignes
# que tu as écrites, il ajoute seulement à la fin.

import json
import os
import re
import urllib.request
from datetime import datetime

PSEUDO = "lohyso"  # en minuscules
NB_COUPS = 40  # nombre de coups pré-remplis dans chaque nouvelle note
DOSSIER = "/storage/emulated/0/Documents/Differe"

# Champs à remplir pour chaque demi-coup. L'ordre dans la note suit la
# notation : le joueur des Blancs joue en premier.
BLOC_MON_COUP = (
    "- Mon coup : \n"
    "    - case quittée bouchait : \n"
    "    - ses réponses forçantes (tout paré ?) : \n"
    "    - ma ligne : \n"
)
BLOC_SON_COUP = (
    "- Son coup : \n"
    "    - lâche / vise : \n"
    "    - ses échecs · prises · menaces : \n"
)


def modele_coup(n, je_joue_blancs):
    """Bloc d'un coup, mon demi-coup avant le sien si je joue les Blancs."""
    if je_joue_blancs:
        corps = BLOC_MON_COUP + BLOC_SON_COUP
    else:
        corps = BLOC_SON_COUP + BLOC_MON_COUP
    return f"### {n}\n{corps}\n"
TERMINEES = os.path.join(DOSSIER, "Terminees")
ENTETES = {"User-Agent": "notes_differe.py (usage personnel, Lohyso)"}

MEMO = """# Mémo F / G

## F · REPRISE (avant de toucher)
1. Je relis mes dernières lignes
2. Son coup : d'où part-il ? (que lâche-t-il)
   où va-t-il ? (que vise-t-il)
3. Ses échecs / prises / menaces
4. Mes échecs / prises / menaces
   (avant tout échange ou coup calme)

## G · AUDIT (avant de valider)
1. Case quittée : que bouchait-elle ?
2. Ses réponses forçantes : je pare tout ?
3. J'écris ma ligne, puis je valide

## RÈGLES
- Coup critique : jamais après 23h
- Rupture d'ouverture : condition vérifiée
- Conditionnels : reprises forcées seulement
"""


def lire_json(url):
    requete = urllib.request.Request(url, headers=ENTETES)
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        return json.loads(reponse.read().decode("utf-8"))


def entete_pgn(pgn, cle):
    m = re.search(r'\[' + cle + r' "([^"]*)"\]', pgn or "")
    return m.group(1) if m else ""


def id_partie(url):
    return url.rstrip("/").split("/")[-1]


def nom_fichier_propre(texte):
    return re.sub(r'[\\/:*?"<>|]', "_", texte)


def infos(partie):
    """Adversaire, couleur (B/N) et ouverture d'une partie de l'API."""
    pgn = partie.get("pgn", "")
    blanc = entete_pgn(pgn, "White") or partie["white"].rstrip("/").split("/")[-1]
    noir = entete_pgn(pgn, "Black") or partie["black"].rstrip("/").split("/")[-1]
    if blanc.lower() == PSEUDO:
        adversaire, couleur = noir, "B"
    else:
        adversaire, couleur = blanc, "N"
    ouverture = entete_pgn(pgn, "ECOUrl").rstrip("/").split("/")[-1].replace("-", " ")
    return adversaire, couleur, ouverture


def notes_existantes():
    """{id de partie: chemin} pour les notes du dossier principal."""
    notes = {}
    for nom in os.listdir(DOSSIER):
        m = re.search(r"\[(\d+)\]\.md$", nom)
        if m:
            notes[m.group(1)] = os.path.join(DOSSIER, nom)
    return notes


def creer_note(partie):
    adversaire, couleur, ouverture = infos(partie)
    gid = id_partie(partie["url"])
    nom = nom_fichier_propre(f"{adversaire} ({couleur}) [{gid}].md")
    debut = datetime.fromtimestamp(partie["start_time"]) if partie.get("start_time") else datetime.now()
    texte = (
        f"# {adversaire} ({couleur}) – début {debut:%d/%m/%Y}\n"
        f"Partie : {partie['url']}\n"
        f"Ouverture : {ouverture or '?'}\n\n"
        "## Notes\n"
        f"(un bloc par coup jusqu'à {NB_COUPS} ; au-delà, copie un bloc à la main)\n\n"
        + "".join(modele_coup(i, couleur == "B") for i in range(1, NB_COUPS + 1))
    )
    with open(os.path.join(DOSSIER, nom), "w", encoding="utf-8") as f:
        f.write(texte)
    print(f"+ note créée : {nom}")


def parties_terminees_recentes():
    """{id: partie} pour les parties différées des deux derniers mois."""
    archives = lire_json(f"https://api.chess.com/pub/player/{PSEUDO}/games/archives")["archives"]
    trouvees = {}
    for url in archives[-2:]:
        for partie in lire_json(url).get("games", []):
            if partie.get("time_class") == "daily":
                trouvees[id_partie(partie["url"])] = partie
    return trouvees


def main():
    os.makedirs(TERMINEES, exist_ok=True)

    memo = os.path.join(DOSSIER, "_Memo F-G.md")
    if not os.path.exists(memo):
        with open(memo, "w", encoding="utf-8") as f:
            f.write(MEMO)
        print("+ mémo F/G créé")

    en_cours = lire_json(f"https://api.chess.com/pub/player/{PSEUDO}/games").get("games", [])
    ids_en_cours = {id_partie(p["url"]) for p in en_cours}
    notes = notes_existantes()

    # 1. Nouvelles parties
    for partie in en_cours:
        if id_partie(partie["url"]) not in notes:
            creer_note(partie)

    # 2. Parties terminées
    a_finir = [gid for gid in notes if gid not in ids_en_cours]
    if a_finir:
        terminees = parties_terminees_recentes()
        for gid in a_finir:
            partie = terminees.get(gid)
            if not partie:
                print(f"? partie {gid} introuvable dans les archives récentes, note laissée en place")
                continue
            chemin = notes[gid]
            resultat = entete_pgn(partie["pgn"], "Termination")
            with open(chemin, "a", encoding="utf-8") as f:
                f.write(f"\n## Fin : {resultat}\n\n## PGN\n{partie['pgn'].strip()}\n")
            os.replace(chemin, os.path.join(TERMINEES, os.path.basename(chemin)))
            print(f"✓ terminée et rangée : {os.path.basename(chemin)}")

    print(f"\n{len(en_cours)} parties en cours. Dossier : {DOSSIER}")


if __name__ == "__main__":
    main()
