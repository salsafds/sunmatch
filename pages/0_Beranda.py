import streamlit as st

from core.database import load_alternatif

st.title("Selamat datang di SunMatch")
st.caption("Sistem pendukung keputusan untuk membantu mahasiswa memilih sunscreen yang paling sesuai.")

data = load_alternatif()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Jumlah Produk", len(data), border=True, icon=":material/inventory_2:")
k2.metric("Jumlah Merek", data["merek"].nunique(), border=True, icon=":material/sell:")
k3.metric("Jumlah Kriteria", 5, border=True, icon=":material/checklist:")
k4.metric("Metode", "AHP + WP", border=True, icon=":material/functions:")

st.subheader("Cara menggunakan")
langkah = [
    (":material/tune:", "1. Isi preferensi", "Pilih jenis kulit, hasil akhir yang disukai, dan bandingkan kepentingan antarkriteria."),
    (":material/balance:", "2. Bobot kriteria", "Sistem menghitung bobot tiap kriteria dengan metode AHP."),
    (":material/calculate:", "3. Nilai produk", "Setiap produk dinilai dengan metode Weighted Product."),
    (":material/emoji_events:", "4. Lihat hasil", "Dapatkan ranking sunscreen yang paling cocok untukmu."),
]
for kolom, (ikon, judul, isi) in zip(st.columns(4), langkah):
    with kolom.container(border=True, height="stretch"):
        st.markdown(f"{ikon} **{judul}**")
        st.caption(isi)

st.subheader("Kriteria yang dinilai")
kriteria = [
    ("C1", "Harga per ml", "Cost", "red"),
    ("C2", "SPF", "Benefit", "green"),
    ("C3", "PA Rating", "Benefit", "green"),
    ("C4", "Kesesuaian Jenis Kulit", "Benefit", "green"),
    ("C5", "Kesesuaian Hasil Akhir", "Benefit", "green"),
]
for kolom, (kode, nama, jenis, warna) in zip(st.columns(5), kriteria):
    with kolom.container(border=True, height="stretch"):
        st.caption(kode)
        st.markdown(f"**{nama}**")
        st.badge(jenis, color=warna)

st.write("")
if st.button("Mulai Rekomendasi", type="primary", icon=":material/arrow_forward:"):
    st.switch_page("pages/2_Preferensi.py")