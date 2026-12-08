from fractions import Fraction

import streamlit as st

from core.ahp import KODE, PASANGAN
from core.scoring import HASIL_AKHIR, JENIS_KULIT, KRITERIA

st.title("Preferensi Pengguna")
st.caption("Ceritakan kondisi kulitmu dan kriteria yang paling penting bagimu.")

sebelumnya = st.session_state.get("input_pengguna", {})
nilai_tersimpan = sebelumnya.get("nilai_pasangan", [1] * len(PASANGAN))

st.subheader("1. Profil kulit")
kiri, kanan = st.container(border=True).columns(2)
jenis_kulit = kiri.selectbox(
    "Jenis kulit kamu",
    JENIS_KULIT,
    index=JENIS_KULIT.index(sebelumnya.get("jenis_kulit", JENIS_KULIT[0])),
)
hasil_akhir = kanan.selectbox(
    "Hasil akhir (finish) yang kamu sukai",
    HASIL_AKHIR,
    index=HASIL_AKHIR.index(sebelumnya.get("hasil_akhir", HASIL_AKHIR[0])),
    help="Matte: tidak berkilap · Natural: seperti kulit asli · Dewy: lembap berkilau · Tinted: memberi sedikit warna",
)