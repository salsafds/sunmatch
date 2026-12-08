import streamlit as st

from core.data import load_alternatif
from core.scoring import SKOR_PA

st.title("Data Alternatif")
st.caption("Daftar produk sunscreen yang dibandingkan beserta karakteristiknya, berdasarkan sumber resmi produsen.")

data = load_alternatif()

LABEL = {
    "kode": "Kode",
    "nama_produk": "Nama Produk",
    "merek": "Merek",
    "spf": "SPF",
    "pa": "PA",
    "tekstur": "Tekstur",
    "jenis_kulit": "Jenis Kulit (Klaim Produsen)",
    "hasil_akhir": "Hasil Akhir",
    "ukuran": "Ukuran (ml/g)",
    "harga": "Harga (Rp)",
    "alasan": "Alasan Dipilih",
    "sumber": "Sumber Resmi",
}

with st.container(border=True):
    f1, f2, f3 = st.columns([3, 2, 2])
    cari = f1.text_input("Cari", placeholder="Cari nama produk atau merek...", icon=":material/search:")
    merek = f2.selectbox("Merek", ["Semua"] + sorted(data["merek"].unique()))
    pa = f3.selectbox("PA", ["Semua"] + list(SKOR_PA))

tampil = data
if cari:
    tampil = tampil[tampil["nama_produk"].str.contains(cari, case=False) | tampil["merek"].str.contains(cari, case=False)]
if merek != "Semua":
    tampil = tampil[tampil["merek"] == merek]
if pa != "Semua":
    tampil = tampil[tampil["pa"] == pa]

st.dataframe(
    tampil.rename(columns=LABEL),
    hide_index=True,
    width="stretch",
    column_config={
        "Harga (Rp)": st.column_config.NumberColumn(format="Rp %d"),
        "Sumber Resmi": st.column_config.LinkColumn(display_text="Buka"),
    },
)
st.caption(f"Menampilkan {len(tampil)} dari {len(data)} produk.")