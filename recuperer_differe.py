# Récupère les parties DIFFÉRÉES (daily) de Lohyso depuis l'API publique de Chess.com
# et les enregistre dans differe.pgn (parties terminées).
# Fonctionne avec Pydroid, sans module à installer.

import json
import os
import urllib.request

PSEUDO = "lohyso"          # en minuscules
DEPUIS = "2026/10"         # premier mois à récupérer (AAAA/MM), "" pour tout
FICHIER = "differe.pgn"
# Dossier « Téléchargements » du téléphone (visible dans l'appli Fichiers).
# Pydroid lance parfois le script depuis un dossier temporaire caché :
# on écrit donc toujours ici.
DOSSIER = "/storage/emulated/0/Download"

ENTETES = {"User-Agent": "recuperer_differe.py (usage personnel, Lohyso)"}


def lire_json(url):
    requete = urllib.request.Request(url, headers=ENTETES)
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        return json.loads(reponse.read().decode("utf-8"))


def main():
    archives = lire_json(
        f"https://api.chess.com/pub/player/{PSEUDO}/games/archives"
    )["archives"]

    parties = []
    for url in archives:
        mois = "/".join(url.rstrip("/").split("/")[-2:])  # "AAAA/MM"
        if DEPUIS and mois < DEPUIS:
            continue
        for partie in lire_json(url).get("games", []):
            if partie.get("time_class") == "daily" and partie.get("pgn"):
                parties.append(partie)
        print(f"{mois} : {len(parties)} parties différées au total")

    parties.sort(key=lambda p: p.get("end_time", 0))

    chemin = os.path.join(DOSSIER, FICHIER)
    with open(chemin, "w", encoding="utf-8") as f:
        for partie in parties:
            f.write(partie["pgn"].strip() + "\n\n")

    print(f"\n{len(parties)} parties différées terminées enregistrées dans :")
    print(chemin)


if __name__ == "__main__":
    main()
