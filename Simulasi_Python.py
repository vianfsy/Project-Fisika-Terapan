import argparse
import csv
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

FOLDER = os.path.dirname(os.path.abspath(__file__))

SERI = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
PENANDA = ["o", "s", "^", "D", "v", "P", "X", "*"]
INK, INK_2, GRID, SUMBU = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
TAMPILKAN_JUDUL = True

def kom(x, fmt="g"):
    return format(x, fmt).replace(".", ",")

DESIMAL = FuncFormatter(lambda v, _: kom(v))

def muat_parameter(jalur):
    with open(jalur, encoding="utf-8") as f:
        return json.load(f)

def sudut_kritis(mu_s, k):
    return math.atan(mu_s * (1.0 + k) / k)

def selesaikan_gerak(theta, k, p):
    g, m, r = p["g"], p["massa_kg"], p["jari_jari_m"]
    inersia = k * m * r * r
    normal = m * g * math.cos(theta)
    A = np.array([[m, 0.0, 1.0],
                  [0.0, inersia, -r],
                  [1.0, -r, 0.0]])
    b = np.array([m * g * math.sin(theta), 0.0, 0.0])
    a, alfa, f = np.linalg.solve(A, b)
    if f <= p["mu_s"] * normal:
        return {"a": a, "alfa": alfa, "f": f, "N": normal, "rezim": "menggelinding"}
    f = p["mu_k"] * normal
    return {"a": g * math.sin(theta) - f / m, "alfa": f * r / inersia, "f": f,
            "N": normal, "rezim": "slip"}

def analitik(theta, k, p):
    g, L, mu_s, mu_k, r = p["g"], p["panjang_lintasan_m"], p["mu_s"], p["mu_k"], p["jari_jari_m"]
    if theta <= sudut_kritis(mu_s, k):
        a, rezim = g * math.sin(theta) / (1.0 + k), "menggelinding"
    else:
        a, rezim = g * (math.sin(theta) - mu_k * math.cos(theta)), "slip"
    t = math.sqrt(2.0 * L / a)
    return {"a": a, "t": t, "v": a * t, "omega_roll": a * t / r, "rezim": rezim}

def simulasi(theta, k, p, dt=None):
    dt = dt or p["dt"]
    L, m, r = p["panjang_lintasan_m"], p["massa_kg"], p["jari_jari_m"]
    gerak = selesaikan_gerak(theta, k, p)
    a, alfa = gerak["a"], gerak["alfa"]
    if a <= 0:
        raise ValueError("Percepatan tidak positif: benda tidak bergerak turun.")
    inersia = k * m * r * r
    t = s = v = w = 0.0
    while True:
        s_b, v_b, w_b = s + v * dt, v + a * dt, w + alfa * dt
        if s_b >= L:
            fr = (L - s) / (s_b - s)
            t_a, v_a, w_a = t + fr * dt, v + fr * (v_b - v), w + fr * (w_b - w)
            break
        s, v, w, t = s_b, v_b, w_b, t + dt
    energi_awal = m * p["g"] * L * math.sin(theta)
    ek_trans, ek_rot = 0.5 * m * v_a ** 2, 0.5 * inersia * w_a ** 2
    return {"t": t_a, "v": v_a, "omega": w_a, "rezim": gerak["rezim"], "f": gerak["f"], "N": gerak["N"],
            "ek_trans": ek_trans, "ek_rot": ek_rot, "energi_awal": energi_awal}

def jalankan_variasi(p):
    baris = []
    L = p["panjang_lintasan_m"]
    for nama, k in p["bentuk"].items():
        for sud in p["sudut_derajat"]:
            th = math.radians(sud)
            sim, ana = simulasi(th, k, p), analitik(th, k, p)
            total = sim["ek_trans"] + sim["ek_rot"]
            menggelinding = sim["rezim"] == "menggelinding"
            baris.append({
                "bentuk": nama, "k": k, "sudut_derajat": sud, "rezim": sim["rezim"],
                "a_analitik_m_s2": ana["a"], "a_numerik_m_s2": 2.0 * L / sim["t"] ** 2,
                "t_analitik_s": ana["t"], "t_numerik_s": sim["t"],
                "galat_t_persen": 100.0 * (sim["t"] - ana["t"]) / ana["t"],
                "v_akhir_m_s": sim["v"], "omega_akhir_rad_s": sim["omega"],
                "gaya_gesek_N": sim["f"], "batas_gesek_statis_N": p["mu_s"] * sim["N"],
                "rasio_gesek_perlu_terhadap_batas": math.tan(th) * k / ((1.0 + k) * p["mu_s"]),
                "theta_kritis_derajat": math.degrees(sudut_kritis(p["mu_s"], k)),
                "fraksi_energi_translasi": sim["ek_trans"] / sim["energi_awal"],
                "fraksi_energi_rotasi": sim["ek_rot"] / sim["energi_awal"],
                "galat_energi_persen": 100.0 * (total - sim["energi_awal"]) / sim["energi_awal"]
                if menggelinding else "",
            })
    return baris

def uji_konvergensi(p):
    nama = p["bentuk_konvergensi"]
    k, th = p["bentuk"][nama], math.radians(p["sudut_konvergensi_derajat"])
    ana = analitik(th, k, p)
    dts, gt, gv = [], [], []
    for dt in p["dt_konvergensi"]:
        sim = simulasi(th, k, p, dt)
        dts.append(dt)
        gt.append(abs(sim["t"] - ana["t"]))
        gv.append(abs(sim["v"] - ana["v"]))
    orde = float(np.polyfit(np.log(dts), np.log(gt), 1)[0])
    return {"bentuk": nama, "sudut": p["sudut_konvergensi_derajat"], "dt": dts,
            "galat_t": gt, "galat_v": gv, "orde": orde}

def analisis_sensor(p):
    s = p["sensor"]
    rng = np.random.default_rng(s["seed"])
    n, g, L = s["jumlah_ulangan"], p["g"], p["panjang_lintasan_m"]
    th0 = math.radians(s["sudut_uji_derajat"])
    baris = []
    for sk in s["skenario"]:
        sig_t, sig_th = sk["sigma_waktu_s"], math.radians(sk["sigma_sudut_derajat"])
        for nama, k in p["bentuk"].items():
            t0 = analitik(th0, k, p)["t"]
            t_ukur = t0 + rng.normal(0.0, sig_t, n)
            th_ukur = th0 + rng.normal(0.0, sig_th, n)
            k_hat = g * np.sin(th_ukur) * t_ukur ** 2 / (2.0 * L) - 1.0
            rel = math.hypot(sig_th / math.tan(th0), 2.0 * sig_t / t0)
            baris.append({
                "skenario": sk["nama"], "bentuk": nama, "k_benar": k,
                "k_rata_rata": float(k_hat.mean()), "bias_k": float(k_hat.mean() - k),
                "sigma_k_simulasi": float(k_hat.std(ddof=1)), "sigma_k_teori": (1.0 + k) * rel,
                "sigma_relatif_persen": 100.0 * float(k_hat.std(ddof=1)) / k,
            })
    return baris

def tulis_csv(jalur, baris):
    with open(jalur, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0].keys()))
        w.writeheader()
        for b in baris:
            w.writerow({kk: (round(v, 6) if isinstance(v, float) else v) for kk, v in b.items()})

def gaya_sumbu(ax, judul, xlabel, ylabel):
    if TAMPILKAN_JUDUL:
        ax.set_title(judul, loc="left", fontsize="large", color=INK)
    ax.set_xlabel(xlabel, color=INK_2)
    ax.set_ylabel(ylabel, color=INK_2)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, linewidth=1)
    for sisi in ("top", "right"):
        ax.spines[sisi].set_visible(False)
    for sisi in ("left", "bottom"):
        ax.spines[sisi].set_color(SUMBU)
    ax.tick_params(colors=INK_2)
    if ax.get_yscale() == "linear":
        ax.yaxis.set_major_formatter(DESIMAL)

def simpan(fig, jalur):
    fig.tight_layout()
    fig.savefig(jalur, dpi=300, facecolor="white")
    plt.close(fig)

def buat_grafik(p, variasi, konv, folder, ukuran=(7.2, 4.4), ukuran_font=10.0):
    plt.rcParams.update({"font.size": ukuran_font})
    bentuk = list(p["bentuk"].items())
    warna = {nama: SERI[i % len(SERI)] for i, (nama, _) in enumerate(bentuk)}
    tanda = {nama: PENANDA[i % len(PENANDA)] for i, (nama, _) in enumerate(bentuk)}
    L, g = p["panjang_lintasan_m"], p["g"]
    sudut = p["sudut_derajat"]

    fig, ax = plt.subplots(figsize=ukuran)
    th = np.linspace(0, max(sudut) + 5, 120)
    for nama, k in bentuk:
        ax.plot(th, g * np.sin(np.radians(th)) / (1 + k), color=warna[nama], lw=2,
                label=f"{nama} (k = {kom(k)})")
        b = [r for r in variasi if r["bentuk"] == nama]
        ax.plot([r["sudut_derajat"] for r in b], [r["a_numerik_m_s2"] for r in b], ls="none",
                marker=tanda[nama], ms=8, mfc=warna[nama], mec="white", mew=2)
    gaya_sumbu(ax, "Percepatan vs sudut (garis: analitik, penanda: simulasi)",
               "Sudut bidang miring θ (derajat)", "Percepatan pusat massa a (m/s²)")
    ax.xaxis.set_major_formatter(DESIMAL)
    ax.legend(frameon=False, loc="upper left", labelcolor=INK_2)
    simpan(fig, os.path.join(folder, "grafik_1_percepatan_vs_sudut.png"))

    fig, ax = plt.subplots(figsize=ukuran)
    lebar = 0.8 / len(bentuk)
    for i, (nama, _) in enumerate(bentuk):
        x = np.arange(len(sudut)) + (i - (len(bentuk) - 1) / 2) * lebar
        y = [next(r["t_numerik_s"] for r in variasi if r["bentuk"] == nama and r["sudut_derajat"] == s)
             for s in sudut]
        ax.bar(x, y, lebar, color=warna[nama], edgecolor="white", linewidth=2, label=nama)
    ax.set_xticks(np.arange(len(sudut)))
    ax.set_xticklabels([f"{s}°" for s in sudut])
    gaya_sumbu(ax, f"Waktu tempuh sepanjang {kom(L)} m", "Sudut bidang miring θ",
               "Waktu tempuh t (s)")
    ax.legend(frameon=False, loc="upper right", labelcolor=INK_2)
    simpan(fig, os.path.join(folder, "grafik_2_waktu_tempuh.png"))

    fig, ax = plt.subplots(figsize=ukuran)
    sud_ref = sudut[len(sudut) // 2]
    for i, (nama, _) in enumerate(bentuk):
        r = next(r for r in variasi if r["bentuk"] == nama and r["sudut_derajat"] == sud_ref)
        rot = 100.0 * r["fraksi_energi_rotasi"]
        ax.bar(i, rot, 0.6, color=warna[nama], edgecolor="white", linewidth=2)
        ax.text(i, rot + 1.5, f"rotasi {rot:.0f}%\ntranslasi {100 - rot:.0f}%", ha="center",
                va="bottom", fontsize="small", color=INK)
    ax.set_xticks(range(len(bentuk)))
    ax.set_xticklabels([n for n, _ in bentuk])
    ax.set_ylim(0, 65)
    gaya_sumbu(ax, "Porsi energi kinetik rotasi di dasar lintasan",
               "Bentuk benda", "Energi rotasi / energi total (%)")
    if TAMPILKAN_JUDUL:
        ax.text(0.0, -0.22, f"Hasil simulasi pada θ = {sud_ref}°. Sisanya adalah energi translasi; "
                "porsi ini tidak bergantung pada θ.", transform=ax.transAxes, fontsize="x-small",
                color=INK_2)
    simpan(fig, os.path.join(folder, "grafik_3_energi_rotasi_translasi.png"))

    fig, ax = plt.subplots(figsize=ukuran)
    dts, gt = np.array(konv["dt"]), np.array(konv["galat_t"])
    c = warna.get(konv["bentuk"], SERI[0])
    lab_acuan = "Acuan orde 1 (galat ∝ Δt)" if TAMPILKAN_JUDUL else "Acuan orde 1"
    lab_data = (f"Galat waktu tempuh ({konv['bentuk']}, θ = {konv['sudut']}°)" if TAMPILKAN_JUDUL
                else "Galat waktu tempuh")
    ax.loglog(dts, gt[0] * dts / dts[0], color=SUMBU, lw=6, solid_capstyle="round", zorder=1,
              label=lab_acuan)
    ax.loglog(dts, gt, color=c, lw=2, marker="o", ms=8, mfc=c, mec="white", mew=2, zorder=3,
              label=lab_data)
    gaya_sumbu(ax, f"Konvergensi metode Euler (orde teramati ≈ {kom(konv['orde'], '.2f')})",
               "Langkah waktu Δt (s)", "|t numerik − t analitik| (s)")
    ax.grid(axis="x", color=GRID, linewidth=1)
    ax.legend(frameon=False, loc="lower right", labelcolor=INK_2)
    simpan(fig, os.path.join(folder, "grafik_4_konvergensi.png"))

    fig, ax = plt.subplots(figsize=ukuran)
    mu = np.linspace(p["mu_s_sapuan"][0], p["mu_s_sapuan"][1], 100)
    for nama, k in bentuk:
        ax.plot(mu, np.degrees(np.arctan(mu * (1 + k) / k)), color=warna[nama], lw=2,
                label=f"{nama} (k = {kom(k)})")
    ax.axhline(max(sudut), color=INK_2, lw=1.5, ls="--")
    ax.text(mu[-1], max(sudut) + 1.2, f"sudut uji maksimum {max(sudut)}°", ha="right", fontsize="small",
            color=INK_2)
    ax.axvline(p["mu_s"], color=SUMBU, lw=1.5, ls=":")
    gaya_sumbu(ax, "Sudut kritis: benda slip bila θ berada di atas kurvanya",
               "Koefisien gesek statis μs", "Sudut kritis θ_kritis (derajat)")
    ax.xaxis.set_major_formatter(DESIMAL)
    ax.text(p["mu_s"] + 0.01, 0.02, f"μs dasar = {kom(p['mu_s'])}", transform=ax.get_xaxis_transform(),
            fontsize="small", color=INK_2)
    ax.legend(frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.38), labelcolor=INK_2)
    simpan(fig, os.path.join(folder, "grafik_5_sudut_kritis.png"))

def periksa(p, variasi, konv, sensor):
    hasil = []

    def cek(nama, nilai, syarat, lulus):
        hasil.append((nama, nilai, syarat, lulus))

    gt = max(abs(r["galat_t_persen"]) for r in variasi)
    cek("Galat waktu tempuh maks. (%)", gt, "< 0.1", gt < 0.1)
    ge = [abs(r["galat_energi_persen"]) for r in variasi if r["galat_energi_persen"] != ""]
    if ge:
        cek("Galat kekekalan energi maks. (%)", max(ge), "< 0.1", max(ge) < 0.1)
    gk = max(abs(r["fraksi_energi_rotasi"] - r["k"] / (1 + r["k"]))
             for r in variasi if r["rezim"] == "menggelinding") if ge else 0.0
    cek("Selisih fraksi energi rotasi vs k/(1+k)", gk, "< 0.001", gk < 0.001)
    cek("Orde konvergensi Euler", konv["orde"], "0.8 - 1.2", 0.8 <= konv["orde"] <= 1.2)
    rasio = max(abs(r["sigma_k_simulasi"] / r["sigma_k_teori"] - 1) for r in sensor)
    cek("Simpangan k: simulasi vs teori (selisih relatif)", rasio, "< 0.2", rasio < 0.2)
    bias = max(abs(r["bias_k"]) / r["k_benar"] for r in sensor if r["sigma_relatif_persen"] < 5)
    cek("Bias k (skenario galat kecil, relatif)", bias, "< 0.05", bias < 0.05)
    return hasil

def cetak_ringkasan(variasi, konv, sensor, pemeriksaan):
    print("\n=== Variasi bentuk x sudut ===")
    print(f"{'Bentuk':<16}{'Sudut':>6}{'Rezim':>15}{'a anal.':>9}{'a num.':>9}{'t anal.':>9}{'t num.':>9}"
          f"{'galat t %':>11}{'f/batas':>9}")
    for r in variasi:
        print(f"{r['bentuk']:<16}{r['sudut_derajat']:>5}°{r['rezim']:>15}{r['a_analitik_m_s2']:>9.4f}"
              f"{r['a_numerik_m_s2']:>9.4f}{r['t_analitik_s']:>9.4f}{r['t_numerik_s']:>9.4f}"
              f"{r['galat_t_persen']:>11.4f}{r['rasio_gesek_perlu_terhadap_batas']:>9.3f}")
    print(f"\n=== Konvergensi ({konv['bentuk']}, {konv['sudut']}°): orde teramati = {konv['orde']:.3f} ===")
    print("\n=== Analisis sensor (estimasi faktor bentuk k) ===")
    for r in sensor:
        print(f"{r['skenario']:<38}{r['bentuk']:<16}k benar={r['k_benar']:.2f}  "
              f"k rata-rata={r['k_rata_rata']:.3f}  sigma(sim)={r['sigma_k_simulasi']:.3f}  "
              f"sigma(teori)={r['sigma_k_teori']:.3f}")
    print("\n=== Pemeriksaan otomatis ===")
    for nama, nilai, syarat, lulus in pemeriksaan:
        print(f"[{'LULUS' if lulus else 'GAGAL'}] {nama}: {nilai:.6f} (syarat {syarat})")

def main():
    ap = argparse.ArgumentParser(description="Simulasi benda menggelinding di bidang miring.")
    ap.add_argument("--config", default=os.path.join(FOLDER, "parameter.json"))
    ap.add_argument("--keluaran", default=os.path.join(FOLDER, "hasil"))
    ap.add_argument("--ukuran-gambar", nargs=2, type=float, default=[7.2, 4.4], metavar=("LEBAR", "TINGGI"),
                    help="ukuran gambar dalam inci (bawaan 7.2 4.4)")
    ap.add_argument("--ukuran-font", type=float, default=10.0, help="ukuran font gambar (bawaan 10)")
    ap.add_argument("--tanpa-judul-gambar", action="store_true",
                    help="hilangkan judul di dalam gambar (untuk paper, judul ada di keterangan gambar)")
    args = ap.parse_args()
    global TAMPILKAN_JUDUL
    TAMPILKAN_JUDUL = not args.tanpa_judul_gambar

    p = muat_parameter(args.config)
    os.makedirs(args.keluaran, exist_ok=True)

    variasi = jalankan_variasi(p)
    konv = uji_konvergensi(p)
    sensor = analisis_sensor(p)

    tulis_csv(os.path.join(args.keluaran, "tabel_variasi.csv"), variasi)
    tulis_csv(os.path.join(args.keluaran, "tabel_sensor.csv"), sensor)
    tulis_csv(os.path.join(args.keluaran, "tabel_konvergensi.csv"),
              [{"dt_s": d, "galat_t_s": e, "galat_v_m_s": ev}
               for d, e, ev in zip(konv["dt"], konv["galat_t"], konv["galat_v"])])
    buat_grafik(p, variasi, konv, args.keluaran, tuple(args.ukuran_gambar), args.ukuran_font)

    pemeriksaan = periksa(p, variasi, konv, sensor)
    cetak_ringkasan(variasi, konv, sensor, pemeriksaan)
    print(f"\nKeluaran tersimpan di: {args.keluaran}")
    return 0 if all(x[3] for x in pemeriksaan) else 1

if __name__ == "__main__":
    raise SystemExit(main())
