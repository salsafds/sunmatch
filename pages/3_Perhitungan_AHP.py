import plotly.express as px
import streamlit as st

from core.proses import jalankan_perhitungan, wajib_input
from core.scoring import KRITERIA

st.title("Perhitungan AHP")
st.caption("Menghitung bobot setiap kriteria dari penilaian perbandingan berpasangan.")

data_input = wajib_input()
_, ahp, _, _ = jalankan_perhitungan(data_input)

st.subheader("1. Matriks perbandingan berpasangan")
st.caption("Disusun dari penilaianmu. Diagonal bernilai 1, dan sel di bawah diagonal adalah kebalikan (1/nilai) dari sel di atasnya.")
matriks = ahp["matriks"].copy()
matriks.loc["Jumlah"] = ahp["jumlah_kolom"]
st.dataframe(matriks.style.format("{:.4f}"), width="stretch")

st.subheader("2. Normalisasi matriks dan bobot")
st.caption("Setiap sel dibagi jumlah kolomnya. Bobot kriteria adalah rata-rata tiap baris.")
normal = ahp["normalisasi"].copy()
normal["Jumlah Baris"] = normal.sum(axis=1)
normal["Bobot"] = ahp["bobot"]
st.dataframe(normal.style.format("{:.4f}"), width="stretch")

tabel_bobot = ahp["bobot"].rename("Bobot").to_frame()
tabel_bobot.insert(0, "Kriteria", [KRITERIA[k][0] for k in tabel_bobot.index])
tabel_bobot["Persentase"] = tabel_bobot["Bobot"] * 100
grafik = px.bar(
    tabel_bobot.reset_index(names="Kode"),
    x="Bobot", y="Kriteria", orientation="h", text=tabel_bobot["Persentase"].map("{:.1f}%".format),
    color_discrete_sequence=["#2563EB"],
)
grafik.update_layout(yaxis={"categoryorder": "total ascending"}, height=320, margin={"t": 20})
st.plotly_chart(grafik, width="stretch")

st.subheader("3. Uji konsistensi")
st.dataframe(ahp["konsistensi"].style.format("{:.4f}"), width="stretch")

k1, k2, k3, k4 = st.columns(4)
k1.metric("λ maks", f"{ahp['lambda_max']:.4f}", border=True)
k2.metric("CI", f"{ahp['ci']:.4f}", border=True)
k3.metric("RI (n = 5)", f"{ahp['ri']:.2f}", border=True)
k4.metric("CR", f"{ahp['cr']:.4f}", border=True)
st.caption("CI = (λ maks − n) / (n − 1)  ·  CR = CI / RI  ·  Penilaian dianggap konsisten jika CR ≤ 0,10.")

if ahp["konsisten"]:
    st.success("Penilaian konsisten. Bobot ini dipakai untuk perhitungan Weighted Product.")
    if st.button("Lanjut ke Perhitungan WP", type="primary", icon=":material/arrow_forward:"):
        st.switch_page("pages/4_Perhitungan_WP.py")
else:
    st.error("Penilaian tidak konsisten. Perbaiki penilaian di halaman Preferensi.")
    st.page_link("pages/2_Preferensi.py", label="Perbaiki penilaian", icon=":material/tune:")