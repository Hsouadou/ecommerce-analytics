import pandas as pd
import os
def calcul_stock_journalier(df_produits: pd.DataFrame, df_commandes: pd.DataFrame) -> pd.DataFrame:
    commandes_par_produit = df_commandes.groupby("product_id")["quantity"].sum()
    df_produits["stock_journalier"] = df_produits["stock"] - df_produits["product_id"].map(commandes_par_produit).fillna(0).astype(int)
    return df_produits[["product_id", "stock_journalier"]]

def suivi_nouveaux_clients(df_clients: pd.DataFrame, historique_path: str) -> pd.DataFrame:
    if os.path.exists(historique_path):
        anciens = pd.read_csv(historique_path)
        nouveaux = df_clients[~df_clients["client_id"].isin(anciens["client_id"])]
    else:
        nouveaux = df_clients.copy()

    print(f"{len(nouveaux)} nouveaux clients détectés")
    return nouveaux

def calcul_ca_mensuel(df_commandes: pd.DataFrame) -> pd.DataFrame:
    df_commandes["order_date"] = pd.to_datetime(df_commandes["order_date"])
    df_commandes["mois"] = df_commandes["order_date"].dt.to_period("M")
    ca = df_commandes.groupby("mois")["amount"].sum().reset_index()
    ca.columns = ["mois", "chiffre_affaires"]
    return ca

