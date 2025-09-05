import pandas as pd
import os
from datetime import datetime
def enregistrer_dataframe(df: pd.DataFrame, dossier: str, date: datetime):
    dossier_complet = os.path.join(dossier, str(date.year), str(date.month))
    os.makedirs(dossier_complet, exist_ok=True)
    chemin = os.path.join(dossier_complet, f"{date.day}.csv")
    df.to_csv(chemin, index=False)
    print(f"Données enregistrées dans : {chemin}")
