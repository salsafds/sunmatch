from pathlib import Path

import pandas as pd

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "alternatif.csv"

KOLOM = [
    "kode", "nama_produk", "merek", "spf", "pa", "tekstur",
    "jenis_kulit", "hasil_akhir", "ukuran", "harga", "alasan", "sumber",
]

def load_alternatif():
    df = pd.read_csv(CSV_PATH).dropna(how="all")
    df.columns = KOLOM
    df["harga"] = df["harga"].astype(str).str.replace(r"\D", "", regex=True).astype(int)
    df["spf"] = df["spf"].astype(str)
    return df