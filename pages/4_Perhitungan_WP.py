import streamlit as st

from core.proses import jalankan_perhitungan, wajib_input, wajib_konsisten
from core.scoring import KRITERIA

st.title("Perhitungan WP")
st.caption("Menilai setiap produk dengan metode Weighted Product berdasarkan bobot AHP.")

data_input = wajib_input()
_, ahp, matriks, wp = jalankan_perhitungan(data_input)
wajib_konsisten(ahp)

with st.container(horizontal=True):
    st.badge(f"Kulit {data_input['jenis_kulit']}", icon=":material/face:")
    st.badge(f"Hasil akhir {data_input['hasil_akhir']}", icon=":material/auto_awesome:", color="violet")

st.subheader("1. Matriks keputusan")
st.caption(
    "Nilai setiap produk pada tiap kriteria. C1 = harga per ml, C2 = SPF (50+ dihitung 51), C3 = PA (1–4), "
    "C4 = kecocokan jenis kulit (1–3), C5 = kecocokan hasil akhir (1–3)."
)
st.dataframe(
    matriks.rename(columns={"kode": "Kode", "nama_produk": "Nama Produk"}).style.format(
        {"C1": "{:,.2f}", "C2": "{:.0f}", "C3": "{:.0f}", "C4": "{:.0f}", "C5": "{:.0f}"}
    ),
    hide_index=True,
    width="stretch",
)

st.subheader("2. Bobot dan pangkat")
st.caption("Kriteria cost (harga) diberi pangkat negatif agar produk yang lebih murah mendapat nilai lebih tinggi.")
tabel_pangkat = wp["pangkat"].rename("Pangkat").to_frame()
tabel_pangkat.insert(0, "Kriteria", [KRITERIA[k][0] for k in tabel_pangkat.index])
tabel_pangkat.insert(1, "Jenis", [KRITERIA[k][1] for k in tabel_pangkat.index])
tabel_pangkat.insert(2, "Bobot AHP", ahp["bobot"])
st.dataframe(tabel_pangkat.style.format({"Bobot AHP": "{:.4f}", "Pangkat": "{:.4f}"}), width="stretch")

st.subheader("3. Vektor S dan vektor V")
st.caption("S = hasil kali (nilai kriteria ^ pangkat) · V = S ÷ total S")
hasil = wp["hasil"].rename(columns={"kode": "Kode", "nama_produk": "Nama Produk", "ranking": "Ranking"})
kolom_angka = [c for c in hasil.columns if c not in ("Kode", "Nama Produk", "Ranking")]
st.dataframe(
    hasil.style.format({c: "{:.4f}" for c in kolom_angka}),
    hide_index=True,
    width="stretch",
)

k1, k2 = st.columns(2)
k1.metric("Total S", f"{wp['hasil']['S'].sum():.4f}", border=True)
k2.metric("Total V", f"{wp['hasil']['V'].sum():.4f}", border=True)

if st.button("Lihat Hasil Rekomendasi", type="primary", icon=":material/arrow_forward:"):
    st.switch_page("pages/5_Hasil.py")