import plotly.express as px
import streamlit as st

from core.proses import jalankan_perhitungan, wajib_input, wajib_konsisten
from core.scoring import KRITERIA

st.title("Hasil Rekomendasi")
st.caption("Sunscreen yang paling sesuai dengan profil dan preferensimu.")

data_input = wajib_input()
data, ahp, _, wp = jalankan_perhitungan(data_input)
wajib_konsisten(ahp)

ranking = wp["ranking"][["ranking", "kode", "V"]].merge(data, on="kode")

with st.container(horizontal=True):
    st.badge(f"Kulit {data_input['jenis_kulit']}", icon=":material/face:")
    st.badge(f"Hasil akhir {data_input['hasil_akhir']}", icon=":material/auto_awesome:", color="violet")

st.subheader("Top 3 untuk kamu")
for kolom, (_, baris) in zip(st.columns(3), ranking.head(3).iterrows()):
    with kolom.container(border=True, height="stretch"):
        st.caption(f"PERINGKAT {baris['ranking']} · {baris['merek'].upper()}")
        st.markdown(f"#### {baris['nama_produk']}")
        with st.container(horizontal=True):
            st.badge(f"SPF {baris['spf']}", color="orange")
            st.badge(baris["pa"], color="blue")
            st.badge(baris["hasil_akhir"], color="gray")
        st.markdown(f"**Rp{baris['harga']:,.0f}** · {baris['ukuran']} ml".replace(",", "."))
        st.caption(f"Cocok untuk: {baris['jenis_kulit']}")
        st.metric("Nilai V", f"{baris['V']:.4f}")

kiri, kanan = st.columns([3, 2])
with kiri.container(border=True):
    st.markdown("**10 besar berdasarkan nilai V**")
    top10 = ranking.head(10).copy()
    top10["label"] = top10["kode"] + " – " + top10["nama_produk"]
    grafik = px.bar(
        top10, x="V", y="label", orientation="h",
        text=top10["V"].map("{:.4f}".format), color_discrete_sequence=["#2563EB"],
        category_orders={"label": top10["label"].tolist()},
    )
    grafik.update_layout(yaxis={"title": None}, xaxis_title=None, height=400, margin={"t": 10, "l": 0})
    st.plotly_chart(grafik, width="stretch")

with kanan.container(border=True):
    st.markdown("**Bobot kriteria dari penilaianmu**")
    bobot = ahp["bobot"].rename_axis("Kode").reset_index(name="Bobot")
    bobot["Kriteria"] = [KRITERIA[k][0] for k in bobot["Kode"]]
    grafik_bobot = px.pie(
        bobot, names="Kriteria", values="Bobot", hole=0.6,
        color_discrete_sequence=["#1D4ED8", "#3B82F6", "#60A5FA", "#93C5FD", "#BFDBFE"],
    )
    grafik_bobot.update_layout(height=400, margin={"t": 10, "b": 10}, legend={"orientation": "h"})
    st.plotly_chart(grafik_bobot, width="stretch")

st.subheader("Ranking lengkap")
st.dataframe(
    ranking[["ranking", "kode", "nama_produk", "merek", "spf", "pa", "jenis_kulit", "hasil_akhir", "harga", "V"]],
    hide_index=True,
    width="stretch",
    column_config={
        "ranking": "Ranking",
        "kode": "Kode",
        "nama_produk": "Nama Produk",
        "merek": "Merek",
        "spf": "SPF",
        "pa": "PA",
        "jenis_kulit": "Jenis Kulit",
        "hasil_akhir": "Hasil Akhir",
        "harga": st.column_config.NumberColumn("Harga (Rp)", format="Rp %d"),
        "V": st.column_config.ProgressColumn("Nilai V", format="%.4f", min_value=0, max_value=float(ranking["V"].max())),
    },
)