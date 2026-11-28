# lanceur.py
# À copier UNE seule fois dans /storage/emulated/0/py/ (Pydroid 3).
# Bibliothèque standard uniquement, aucun module à installer.
#
# Rôle : télécharger la DERNIÈRE version du script choisi depuis ce dépôt
# PUBLIC GitHub (sans token), puis l'exécuter. Sans réseau : lance la copie
# locale existante et le signale.

import os
import runpy
import urllib.request
import urllib.error

# Dossier Android où vivent les scripts (pas de __file__ : Pydroid lance
# parfois depuis un dossier temporaire caché).
DOSSIER = "/storage/emulated/0/py"

# Dépôt public où sont publiés les scripts (branche main).
BASE_URL = "https://raw.githubusercontent.com/SaPetit/chess/main"
ENTETES = {"User-Agent": "lanceur-echecs (usage personnel, Lohyso)"}

# Menu : numéro -> nom de script
SCRIPTS = {
    "1": "notes_differe.py",
    "2": "recuperer_differe.py",
}


def telecharger(nom):
    """Télécharge `nom` depuis GitHub et l'écrit dans DOSSIER.
    Renvoie True si la mise à jour a réussi, False sinon (pas de réseau, 404…)."""
    url = f"{BASE_URL}/{nom}"
    requete = urllib.request.Request(url, headers=ENTETES)
    try:
        with urllib.request.urlopen(requete, timeout=30) as reponse:
            contenu = reponse.read()
    except (urllib.error.URLError, OSError) as e:
        print(f"  (pas de mise à jour : {e})")
        return False
    with open(os.path.join(DOSSIER, nom), "wb") as f:
        f.write(contenu)
    print(f"  ✓ {nom} mis à jour depuis GitHub")
    return True


def executer(nom):
    """Lance la copie locale de `nom` comme un programme autonome."""
    chemin = os.path.join(DOSSIER, nom)
    if not os.path.exists(chemin):
        print(f"  ✗ {nom} introuvable en local, et impossible de le télécharger.")
        return
    print(f"\n--- {nom} ---\n")
    runpy.run_path(chemin, run_name="__main__")


def main():
    os.makedirs(DOSSIER, exist_ok=True)

    print("=== Scripts échecs différé ===")
    print("  1 = notes_differe      (prépare les notes des parties)")
    print("  2 = recuperer_differe  (exporte les parties terminées en PGN)")
    choix = input("Ton choix (1/2) : ").strip()

    nom = SCRIPTS.get(choix)
    if not nom:
        print("Choix invalide. Relance le lanceur et tape 1 ou 2.")
        return

    print(f"\nRecherche d'une mise à jour de {nom}…")
    if not telecharger(nom):
        print("  → j'utilise la copie locale existante.")

    executer(nom)


if __name__ == "__main__":
    main()
