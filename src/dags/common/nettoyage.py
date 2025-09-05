import pandas as pd
def nettoyer_clients(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates()
    df = df.dropna(subset=["client_id", "email"])
    df["email"] = df["email"].str.lower().str.strip()
    return df

def nettoyer_commandes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates()
    df = df.dropna(subset=["order_id", "client_id", "order_date", "amount"])
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["amount"] = df["amount"].astype(float)
    return df

def nettoyer_produits(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates()
    df = df.dropna(subset=["product_id", "stock"])
    df["stock"] = df["stock"].astype(int)
    return df
