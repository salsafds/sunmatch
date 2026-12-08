from fractions import Fraction

import streamlit as st

from core.ahp import KODE, PASANGAN, SKALA, hitung_ahp, pasangan_paling_menyimpang, rentang_pasangan
from core.scoring import HASIL_AKHIR, JENIS_KULIT, KRITERIA

st.title("Preferensi Pengguna")
st.caption("Ceritakan kondisi kulitmu dan kriteria yang paling penting bagimu.")

ARTI = {1: "sama penting", 2: "sedikit lebih penting", 3: "sedikit lebih penting", 4: "lebih penting",
        5: "lebih penting", 6: "sangat lebih penting", 7: "sangat lebih penting",
        8: "mutlak lebih penting", 9: "mutlak lebih penting"}

def nama(indeks):
    return KRITERIA[KODE[indeks]][0]

def label_skala(nilai):
    if nilai == 1:
        return "1"
    return str(int(nilai)) if nilai > 1 else str(Fraction(nilai).limit_denominator(9))

def tafsiran(nilai, a, b):
    if nilai == 1:
        return f"{a} dan {b} **sama penting**"
    if nilai > 1:
        return f"**{a}** {ARTI[int(nilai)]} daripada {b} (nilai {int(nilai)})"
    return f"**{b}** {ARTI[round(1 / nilai)]} daripada {a} (nilai {round(1 / nilai)})"

def kalimat(nilai, a, b):
    if abs(nilai - 1) < 1e-9:
        return f"{a} dan {b} sama penting"
    if nilai > 1:
        return f"{a} {round(nilai)}× lebih penting dari {b}"
    return f"{b} {round(1 / nilai)}× lebih penting dari {a}"

def ujung(nilai, a, b):
    if nilai == 1:
        return "sama penting"
    return f"{a} {int(nilai)}×" if nilai > 1 else f"{b} {round(1 / nilai)}×"

def keterangan_batas(opsi, alasan, i, j):
    a, b = nama(i), nama(j)
    if len(opsi) == 1:
        batas = f"Nilai ditetapkan **{ujung(opsi[0], a, b)}**"
    else:
        batas = f"Pilihan dibatasi dari **{ujung(opsi[0], a, b)}** sampai **{ujung(opsi[-1], a, b)}**"
    sebab = "; ".join(f"“{kalimat(n1, a, nama(k))}” dan “{kalimat(n2, nama(k), b)}”" for k, n1, n2 in alasan)
    return f"{batas} karena kamu sudah menilai {sebab}."

def terdekat(nilai, opsi):
    return min(opsi, key=lambda s: abs(s - nilai))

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

st.subheader("2. Tingkat kepentingan kriteria")
st.caption(
    "Geser ke **kiri** jika kriteria di kiri lebih penting, ke **kanan** jika kriteria di kanan lebih penting, "
    "dan biarkan di **tengah (1)** jika keduanya sama penting. Makin jauh dari tengah, makin besar perbedaannya."
)
st.caption(
    "Mulai pertanyaan ke-5, pilihan yang tersedia menyesuaikan jawabanmu sebelumnya agar penilaian tetap logis. "
    "Contoh: jika A lebih penting dari B dan B lebih penting dari C, maka A otomatis lebih penting dari C."
)

jawaban = {}
nilai_pasangan = []
for nomor, ((i, j), simpanan) in enumerate(zip(PASANGAN, nilai_tersimpan), start=1):
    a, b = nama(i), nama(j)
    kunci = f"pasangan_{nomor}"
    opsi, alasan = rentang_pasangan(jawaban, i, j)

    if kunci not in st.session_state:
        st.session_state[kunci] = terdekat(simpanan, SKALA)
    disesuaikan = st.session_state[kunci] not in opsi
    if disesuaikan:
        st.session_state[kunci] = terdekat(st.session_state[kunci], opsi)

    kol_a, kol_slider, kol_b = st.container(border=True).columns([2, 5, 2])
    kol_a.markdown(f"<div style='text-align:right; padding-top:2rem'><b>{KODE[i]}</b><br>{a}</div>", unsafe_allow_html=True)
    nilai = kol_slider.select_slider(
        f"Perbandingan {nomor}",
        options=opsi,
        format_func=label_skala,
        key=kunci,
        disabled=len(opsi) == 1,
    )
    kol_slider.caption(tafsiran(nilai, a, b))
    if alasan and len(opsi) < len(SKALA):
        kol_slider.caption(keterangan_batas(opsi, alasan, i, j))
    if disesuaikan:
        kol_slider.caption("Nilai digeser otomatis karena jawaban sebelumnya berubah.")
    kol_b.markdown(f"<div style='padding-top:2rem'><b>{KODE[j]}</b><br>{b}</div>", unsafe_allow_html=True)

    jawaban[(i, j)] = nilai
    nilai_pasangan.append(nilai)

pratinjau = hitung_ahp(nilai_pasangan)
if not pratinjau["konsisten"]:
    i, j = pasangan_paling_menyimpang(nilai_pasangan)
    st.error(
        f"Kombinasi penilaianmu terlalu ekstrem untuk diolah (CR = {pratinjau['cr']:.4f}). "
        f"Coba kurangi selisih pada perbandingan **{nama(i)} vs {nama(j)}** atau pada pertanyaan-pertanyaan awal."
    )

if st.button("Hitung Rekomendasi", type="primary", icon=":material/arrow_forward:", disabled=not pratinjau["konsisten"]):
    st.session_state["input_pengguna"] = {
        "jenis_kulit": jenis_kulit,
        "hasil_akhir": hasil_akhir,
        "nilai_pasangan": nilai_pasangan,
    }
    st.switch_page("pages/3_Perhitungan_AHP.py")