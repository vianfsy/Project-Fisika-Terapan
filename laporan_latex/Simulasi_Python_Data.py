import csv
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROYEK = os.path.dirname(HERE)

def baca(nama):
    with open(os.path.join(PROYEK, "hasil", nama), encoding="utf-8") as f:
        return list(csv.DictReader(f))

def koma(x, d):
    return f"{x:.{d}f}".replace(".", ",")

def tulis(jalur, isi):
    os.makedirs(os.path.dirname(jalur), exist_ok=True)
    with open(jalur, "w", encoding="utf-8") as f:
        f.write(isi)

p = json.load(open(os.path.join(PROYEK, "parameter.json"), encoding="utf-8"))
V, S, K = baca("tabel_variasi.csv"), baca("tabel_sensor.csv"), baca("tabel_konvergensi.csv")
bentuk = list(p["bentuk"])
sudut = p["sudut_derajat"]
B1, B2, B3 = bentuk
S1, S2, S3 = sudut

def baris(b, s):
    return next(r for r in V if r["bentuk"] == b and int(r["sudut_derajat"]) == s)

tulis(os.path.join(HERE, "data", "percepatan.dat"),
      "# sudut  a_bola  a_silinder  a_cincin  (hasil simulasi, m/s^2)\n" +
      "".join(f"{s} " + " ".join(f"{float(baris(b, s)['a_numerik_m_s2']):.6f}" for b in bentuk) + "\n"
              for s in sudut))
tulis(os.path.join(HERE, "data", "waktu.dat"),
      "# sudut  t_bola  t_silinder  t_cincin  (hasil simulasi, s)\n" +
      "".join(f"{s} " + " ".join(f"{float(baris(b, s)['t_numerik_s']):.6f}" for b in bentuk) + "\n"
              for s in sudut))
tulis(os.path.join(HERE, "data", "energi.dat"),
      "# bentuk  persen_energi_rotasi  nomor_warna\n" +
      "".join(f'"{b}" {100 * float(baris(b, S2)["fraksi_energi_rotasi"]):.4f} {i + 1}\n'
              for i, b in enumerate(bentuk)))
dts = np.array([float(r["dt_s"]) for r in K])
err = np.array([float(r["galat_t_s"]) for r in K])
tulis(os.path.join(HERE, "data", "konvergensi.dat"),
      "# dt  galat_waktu_tempuh  acuan_orde_1\n" +
      "".join(f"{d:.6g} {e:.6g} {err[0] * d / dts[0]:.6g}\n" for d, e in zip(dts, err)))
k1, k2, k3 = (p["bentuk"][b] for b in bentuk)
tulis(os.path.join(HERE, "data", "parameter.gp"),
      f"g = {p['g']}\nk1 = {k1}\nk2 = {k2}\nk3 = {k3}\nmus = {p['mu_s']}\nsudut_maks = {max(sudut)}\n")

isi = ""
for r in V:
    isi += (f"{r['bentuk']} & {r['sudut_derajat']} & {koma(float(r['a_analitik_m_s2']), 4)} & "
            f"{koma(float(r['a_numerik_m_s2']), 4)} & {koma(float(r['t_analitik_s']), 4)} & "
            f"{koma(float(r['t_numerik_s']), 4)} & {koma(float(r['galat_t_persen']), 4)} \\\\\n")
tulis(os.path.join(HERE, "tabel", "variasi.tex"), isi + "\\bottomrule\n")

nama_sk = {"Stopwatch": "Stopwatch + penggaris", "Photogate": "Photogate + inklinometer"}
isi = ""
for r in S:
    sk = next(v for kk, v in nama_sk.items() if kk in r["skenario"])
    isi += (f"{sk} & {r['bentuk']} & {koma(float(r['k_benar']), 2)} & "
            f"{koma(float(r['k_rata_rata']), 3)} & {koma(float(r['sigma_k_simulasi']), 3)} \\\\\n")
tulis(os.path.join(HERE, "tabel", "sensor.tex"), isi + "\\bottomrule\n")

orde = float(np.polyfit(np.log(dts), np.log(err), 1)[0])
krit = [float(baris(b, S2)["theta_kritis_derajat"]) for b in bentuk]
sig = lambda i: [float(r["sigma_k_simulasi"]) for r in S if p["sensor"]["skenario"][i]["nama"] == r["skenario"]]
sw, pg = sig(0), sig(1)
dK = abs(k2 - k1)
t10 = [float(baris(b, S2)["t_analitik_s"]) for b in bentuk]
a10 = [float(baris(b, S2)["a_analitik_m_s2"]) for b in bentuk]
frot = [100 * float(baris(b, S2)["fraksi_energi_rotasi"]) for b in bentuk]
mu2, muk2 = 0.10, 0.08
a_slip = p["g"] * (math.sin(math.radians(S3)) - muk2 * math.cos(math.radians(S3)))
M = {
    "galatT": koma(max(abs(float(r["galat_t_persen"])) for r in V), 4),
    "galatE": koma(max(abs(float(r["galat_energi_persen"])) for r in V), 4),
    "selFrak": koma(max(abs(float(r["fraksi_energi_rotasi"]) - float(r["k"]) / (1 + float(r["k"]))) for r in V), 5),
    "orde": koma(orde, 2),
    "aBola": koma(a10[0], 4), "aSil": koma(a10[1], 4), "aCin": koma(a10[2], 4),
    "tBola": koma(t10[0], 3), "tSil": koma(t10[1], 3), "tCin": koma(t10[2], 3),
    "lbhLama": koma(100 * (float(baris(B3, S2)["t_numerik_s"]) / float(baris(B1, S2)["t_numerik_s"]) - 1), 1),
    "tBolaMin": koma(float(baris(B1, S1)["t_numerik_s"]), 3),
    "tBolaMaks": koma(float(baris(B1, S3)["t_numerik_s"]), 3),
    "pctCepat": koma(100 * (1 - float(baris(B1, S3)["t_numerik_s"]) / float(baris(B1, S1)["t_numerik_s"])), 0),
    "kritBola": koma(krit[0], 1), "kritSil": koma(krit[1], 1), "kritCin": koma(krit[2], 1),
    "rasioMax": koma(max(float(r["rasio_gesek_perlu_terhadap_batas"]) for r in V), 3),
    "eBola": koma(frot[0], 0), "eSil": koma(frot[1], 0), "eCin": koma(frot[2], 0),
    "swMin": koma(min(sw), 3), "swMax": koma(max(sw), 3),
    "pgMin": koma(min(pg), 3), "pgMax": koma(max(pg), 3),
    "kaliMin": koma(dK / max(pg), 0), "kaliMax": koma(dK / min(pg), 0),
    "aSlip": koma(a_slip, 3), "aCinLima": koma(float(baris(B3, S3)["a_analitik_m_s2"]), 3),
    "rasioSlip": koma(math.tan(math.radians(S3)) * k3 / ((1 + k3) * mu2), 2),
}
tulis(os.path.join(HERE, "angka.tex"),
      "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
print("Selesai: data/, tabel/, angka.tex")
for k, v in M.items():
    print(f"  {k:10s} = {v}")
