# lanceur.py
# À copier UNE seule fois dans /storage/emulated/0/py/ (Pydroid 3).
# Bibliothèque standard uniquement, aucun module à installer.
#
# Rôle : télécharger la DERNIÈRE version des scripts depuis ce dépôt PUBLIC
# GitHub (sans token), puis les exécuter TOUS, l'un après l'autre.
# Sans réseau : lance les copies locales existantes et le signale.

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

# Scripts à exécuter, dans l'ordre : d'abord les notes, puis l'export PGN.
SCRIPTS = (
    "notes_differe.py",
    "recuperer_differe.py",
)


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
    try:
        runpy.run_path(chemin, run_name="__main__")
    except Exception as e:
        # Un échec d'un script ne doit pas empêcher l'autre de tourner.
        print(f"  ✗ {nom} a échoué : {e}")


def main():
    os.makedirs(DOSSIER, exist_ok=True)
    print("=== Scripts échecs différé : notes puis export PGN ===")
    for nom in SCRIPTS:
        print(f"\nRecherche d'une mise à jour de {nom}…")
        if not telecharger(nom):
            print("  → j'utilise la copie locale existante.")
        executer(nom)
    print("\n=== Terminé. ===")


if __name__ == "__main__":
    main()
