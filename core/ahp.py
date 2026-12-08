import numpy as np
import pandas as pd

KODE = ["C1", "C2", "C3", "C4", "C5"]
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
BATAS_CR = 0.10

PASANGAN = [(i, j) for i in range(len(KODE)) for j in range(i + 1, len(KODE))]

def buat_matriks(nilai_pasangan):
    n = len(KODE)
    A = np.ones((n, n))
    for (i, j), nilai in zip(PASANGAN, nilai_pasangan):
        A[i, j] = nilai
        A[j, i] = 1 / nilai
    return A

def hitung_ahp(nilai_pasangan):
    A = buat_matriks(nilai_pasangan)
    n = len(A)

    jumlah_kolom = A.sum(axis=0)
    normalisasi = A / jumlah_kolom
    bobot = normalisasi.mean(axis=1)

    a_kali_w = A @ bobot
    lambda_i = a_kali_w / bobot
    lambda_max = lambda_i.mean()
    ci = (lambda_max - n) / (n - 1)
    cr = ci / RI[n] if RI[n] else 0.0

    return {
        "matriks": pd.DataFrame(A, index=KODE, columns=KODE),
        "jumlah_kolom": pd.Series(jumlah_kolom, index=KODE),
        "normalisasi": pd.DataFrame(normalisasi, index=KODE, columns=KODE),
        "bobot": pd.Series(bobot, index=KODE),
        "konsistensi": pd.DataFrame({"A × w": a_kali_w, "Bobot (w)": bobot, "(A × w) / w": lambda_i}, index=KODE),
        "lambda_max": lambda_max,
        "ci": ci,
        "ri": RI[n],
        "cr": cr,
        "konsisten": cr <= BATAS_CR,
    }

SKALA = [9, 8, 7, 6, 5, 4, 3, 2, 1, 1/2, 1/3, 1/4, 1/5, 1/6, 1/7, 1/8, 1/9]
_EPS = 1e-9
_LOG_MAX = np.log(9)

def _log_nilai(jawaban, a, b):
    if (a, b) in jawaban:
        return np.log(jawaban[(a, b)])
    if (b, a) in jawaban:
        return -np.log(jawaban[(b, a)])
    return None

def rentang_pasangan(jawaban, i, j):
    bawah, atas = -_LOG_MAX, _LOG_MAX
    jalur = []
    for k in range(len(KODE)):
        if k in (i, j):
            continue
        x1, x2 = _log_nilai(jawaban, i, k), _log_nilai(jawaban, k, j)
        if x1 is None or x2 is None:
            continue
        if x1 >= -_EPS and x2 >= -_EPS:
            lo, hi = max(x1, x2), min(x1 + x2, _LOG_MAX)
        elif x1 <= _EPS and x2 <= _EPS:
            lo, hi = max(x1 + x2, -_LOG_MAX), min(x1, x2)
        else:
            lo, hi = min(x1, x2), max(x1, x2)
        bawah, atas = max(bawah, lo), min(atas, hi)
        jalur.append((k, x1, x2, lo, hi))

    alasan = [
        (k, float(np.exp(x1)), float(np.exp(x2)))
        for k, x1, x2, lo, hi in jalur
        if abs(lo - bawah) < 1e-6 or abs(hi - atas) < 1e-6
    ]
    opsi = [s for s in SKALA if bawah - _EPS <= np.log(s) <= atas + _EPS]
    if not opsi:
        tengah = (bawah + atas) / 2
        opsi = [min(SKALA, key=lambda s: abs(np.log(s) - tengah))]
    return opsi, alasan

def pasangan_paling_menyimpang(nilai_pasangan):
    bobot = hitung_ahp(nilai_pasangan)["bobot"].values
    selisih = [abs(np.log(nilai) - np.log(bobot[i] / bobot[j])) for (i, j), nilai in zip(PASANGAN, nilai_pasangan)]
    return PASANGAN[int(np.argmax(selisih))]