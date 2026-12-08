import streamlit as st

from core.ahp import hitung_ahp
from core.data import load_alternatif
from core.scoring import matriks_keputusan
from core.wp import hitung_wp

def ambil_input():
    return st.session_state.get("input_pengguna")

def wajib_input():
    data_input = ambil_input()
    if data_input is None:
        st.warning("Kamu belum mengisi preferensi. Isi dulu di halaman Preferensi.")
        st.page_link("pages/2_Preferensi.py", label="Ke halaman Preferensi", icon=":material/tune:")
        st.stop()
    return data_input

def jalankan_perhitungan(data_input):
    ahp = hitung_ahp(data_input["nilai_pasangan"])
    data = load_alternatif()
    matriks = matriks_keputusan(data, data_input["jenis_kulit"], data_input["hasil_akhir"])
    wp = hitung_wp(matriks, ahp["bobot"])
    return data, ahp, matriks, wp

def wajib_konsisten(ahp):
    if not ahp["konsisten"]:
        st.error(
            f"Penilaian perbandingan belum konsisten (CR = {ahp['cr']:.4f} > 0,10). "
            "Perbaiki penilaian di halaman Preferensi agar hasil rekomendasi bisa dihitung."
        )
        st.page_link("pages/2_Preferensi.py", label="Perbaiki penilaian", icon=":material/tune:")
        st.stop()