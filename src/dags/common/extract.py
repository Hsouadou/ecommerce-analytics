import os
import io
import pandas as pd
import sqlite3
from datetime import datetime

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

#Authentification Google Drive
SCOPES = ['https://www.googleapis.com/auth/drive']
SERVICE_ACCOUNT_FILE = os.path.join("config", "credentials.json")

def connect_to_drive():
    if not os.path.exists(SERVICE_ACCOUNT_FILE):
        raise FileExistsError(f"❌ Fichier de credentials introuvable : {SERVICE_ACCOUNT_FILE}")
    creds = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('drive', 'v3', credentials=creds)
    return service

# Extraction des clients depuis Drive
def extract_clients(date: datetime, service=None):
    if service is None:
        service = connect_to_drive()

    filename = f"clients_{date.strftime('%Y-%m-%d')}.csv"
    print(f"🔍 Recherche du fichier : {filename}")

    results = service.files().list(
        q=f"name='{filename}' and mimeType!='application/vnd.google-apps.folder'",
        spaces='drive',
        fields='files(id, name)'
    ).execute()

    files = results.get('files', [])
    if not files:
        print(f"⚠️ Aucun fichier trouvé pour la date {date.strftime('%Y-%m-%d')}")
        return

    file_id = files[0]['id']
    print(f"📄 Fichier trouvé : {files[0]['name']} (ID : {file_id})")

    local_folder = os.path.join("data", "bruts", "clients", str(date.year), str(date.month))
    os.makedirs(local_folder, exist_ok=True)
    local_path = os.path.join(local_folder, f"{date.day}.csv")

    request = service.files().get_media(fileId=file_id)
    with open(local_path, 'wb') as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"📥 Téléchargement {int(status.progress() * 100)}%")

    print(f"Fichier enregistré dans : {local_path}")

# Extraction des produits depuis Drive
def extract_products(date: datetime, service=None):
    if service is None:
        service = connect_to_drive()

    filename = "products.csv"
    print(f"🔍 Recherche du fichier : {filename}")

    results = service.files().list(
        q=f"name='{filename}' and mimeType!='application/vnd.google-apps.folder'",
        spaces='drive',
        fields='files(id, name)'
    ).execute()

    files = results.get('files', [])
    if not files:
        print(f"⚠️ Aucun fichier 'products.csv' trouvé.")
        return

    file_id = files[0]['id']
    print(f" Fichier trouvé : {files[0]['name']} (ID : {file_id})")

    local_folder = os.path.join("data", "bruts", "products", str(date.year), str(date.month))
    os.makedirs(local_folder, exist_ok=True)
    local_path = os.path.join(local_folder, f"{date.day}.csv")

    request = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        status, done = downloader.next_chunk()
        print(f" Téléchargement {int(status.progress() * 100)}%")

    fh.seek(0)
    data = pd.read_csv(fh)
    filtered = data[data.date == date.strftime("%Y-%m-%d")]

    if filtered.shape[0] > 0:
        filtered.to_csv(local_path, index=False)
        print(f" Fichier filtré et enregistré dans : {local_path}")
    else:
        print(f" Aucun produit trouvé pour la date {date.strftime('%Y-%m-%d')}")

#  Extraction des commandes depuis SQLite
def extract_orders(date: datetime, service=None, table_name="ecommerce_orders"):
    if service is None:
        service = connect_to_drive()

    filename = "ecommerce_orders_may2024.db"
    print(f" Recherche du fichier : {filename}")

    results = service.files().list(
        q=f"name='{filename}' and mimeType!='application/vnd.google-apps.folder'",
        spaces='drive',
        fields='files(id, name)'
    ).execute()

    files = results.get('files', [])
    if not files:
        print(f" Fichier '{filename}' introuvable dans Drive.")
        return

    file_id = files[0]['id']
    print(f" Fichier trouvé : {files[0]['name']} (ID : {file_id})")

    local_folder = os.path.join("data", "bruts", "ecommerce_orders")
    os.makedirs(local_folder, exist_ok=True)
    local_db_path = os.path.join(local_folder, filename)

    #  Télécharger la base .db
    request = service.files().get_media(fileId=file_id)
    with open(local_db_path, 'wb') as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f" Téléchargement {int(status.progress() * 100)}%")

    print(f" Base de données enregistrée dans : {local_db_path}")

    #  Extraction des commandes
    conn = sqlite3.connect(local_db_path)
    try:
        date_str = date.strftime("%Y-%m-%d")
        df = pd.read_sql_query(f"SELECT * FROM {table_name} WHERE order_date = '{date_str}'", conn)
    finally:
        conn.close()

    if df.shape[0] > 0:
        dated_folder = os.path.join(local_folder, str(date.year), str(date.month))
        os.makedirs(dated_folder, exist_ok=True)
        local_csv_path = os.path.join(dated_folder, f"{date.day}.csv")
        df.to_csv(local_csv_path, index=False)
        print(f" Commandes du {date_str} enregistrées dans : {local_csv_path}")
    else:
        print(f" Aucune commande trouvée pour le {date_str}")
