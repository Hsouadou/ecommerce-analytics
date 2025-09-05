import gdown #bibliothèque Python très pratique qui te permet de télécharger facilement des fichiers depuis Google Drive
import os   #module standard Python pour gérer les dossiers, chemins, et commandes système.


def importation_fichier(file_id, nom_fichier_local):
    dossier = "data/brut"
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, nom_fichier_local)
    if os.path.exists(chemin): # Cette condition permet d'éviter de télécharger le fichier 2 fois
        print(f"Fichier dèjà présent : {chemin}")
        return
    url = f"https://drive.google.com/uc?id={file_id}" #  Construire l’URL de téléchargement à partir de l’ID du fichier
    gdown.download(url, chemin, quiet=False)
    print(f"Fichier téléchargé avec succès: {chemin} ")


def importation_fichiers_depuis_liste(fichier_ids, dossier_destination):
    os.makedirs(dossier_destination, exist_ok=True)
    with open(fichier_ids, 'r') as f:
        ids = [ligne.strip() for ligne in f if ligne.strip()]
    for file_id in ids:
        url = f"https://drive.google.com/uc?id={file_id}"
        chemin_local = os.path.join(dossier_destination, f"{file_id}.csv")
        if os.path.exists(chemin_local):
            print(f"Fichier déjá présent : {chemin_local}")
            continue
        print(f"Téléchargement : {url}")
        gdown.download(url, chemin_local, quiet=False)
    print(f"Tous les fichiers ont été téléchargé dans {dossier_destination}")



""" def importation_dossier(folder_id):
    dossier_local = "data/brut/clients"
    os.makedirs(dossier_local, exist_ok=True)
    url = f"https://drive.google.com/folders/{folder_id}"
    os.system(f"gdown --folder {url}") #Utiliser une commande système pour lancer gdown en mode dossier
                                        #Télécharge tous les fichiers du dossier Drive dans ton projet
    print(f"Dossier téléchargé") """


importation_fichier("1CWZcBEqzeeB48QYzV7lyMrUkkTz2PQ9J", "ecommerce_orders_may2024.db")
importation_fichiers_depuis_liste("scripts/fichiers_a_importer.txt", "data/brut/clients")
importation_fichier("1fZQmPeqdyR5kxQ3DiUf3U24q4CvKV-mF", "products.csv")
#importation_dossier("1KO5tu18-JzoULnN0VzMv7_KzzGxq9ezp")
