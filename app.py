import streamlit as st

st.set_page_config(page_title="SunMatch", page_icon="assets/logo.svg", layout="wide")
st.logo("assets/logo.svg", size="large")

halaman = st.navigation({
    "Menu": [
        st.Page("pages/0_Beranda.py", title="Beranda", icon=":material/home:", default=True),
        st.Page("pages/1_Data_Alternatif.py", title="Data Alternatif", icon=":material/inventory_2:"),
    ],
    "Rekomendasi": [
        st.Page("pages/2_Preferensi.py", title="Preferensi", icon=":material/tune:"),
        st.Page("pages/3_Perhitungan_AHP.py", title="Perhitungan AHP", icon=":material/balance:"),
        st.Page("pages/4_Perhitungan_WP.py", title="Perhitungan WP", icon=":material/calculate:"),
        st.Page("pages/5_Hasil.py", title="Hasil Rekomendasi", icon=":material/emoji_events:"),
    ],
})
halaman.run()