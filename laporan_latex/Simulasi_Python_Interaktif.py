import argparse
import json
import math
import os
import sys

import numpy as np

FOLDER = os.path.dirname(os.path.abspath(__file__))

BAWAAN = {"g": 9.81, "L": 2.0, "mu_s": 0.30, "mu_k": 0.25,
          "bentuk": {"Bola pejal": 0.4, "Silinder pejal": 0.5, "Cincin": 1.0}}

def muat_parameter():
    hasil = dict(BAWAAN)
    for lokasi in (os.path.join(FOLDER, "parameter.json"),
                   os.path.join(FOLDER, "..", "parameter.json")):
        if os.path.exists(lokasi):
            with open(lokasi, encoding="utf-8") as f:
                data = json.load(f)
            for kunci in ("g", "L", "mu_s", "mu_k", "bentuk"):
                if kunci in data:
                    hasil[kunci] = data[kunci]
            break
    return hasil

P = muat_parameter()
G, PANJANG = float(P["g"]), float(P["L"])
BENTUK = dict(P["bentuk"])
NAMA = list(BENTUK)
WARNA = ["#257de0", "#f47230", "#00b894"]
R_TAMPIL = 0.10

def gerak(sudut_deg, k, mu_s, mu_k):
    th = math.radians(sudut_deg)
    slip = math.tan(th) > mu_s * (1 + k) / k
    if slip:
        mk = min(mu_k, 0.9 * mu_s)
        a = G * (math.sin(th) - mk * math.cos(th))
        alfa = mk * G * math.cos(th) / (k * R_TAMPIL)
    else:
        a = G * math.sin(th) / (1 + k)
        alfa = a / R_TAMPIL
    return a, alfa, slip

def waktu_teori(a):
    return math.sqrt(2 * PANJANG / a)

def sudut_kritis(k, mu_s):
    return math.degrees(math.atan(mu_s * (1 + k) / k))

class Balapan:
    def __init__(self, sudut=10.0, mu_s=None):
        self.mu_k = float(P["mu_k"])
        self.atur(sudut, float(P["mu_s"]) if mu_s is None else mu_s)

    def atur(self, sudut, mu_s):
        self.sudut, self.mu_s = float(sudut), float(mu_s)
        self.benda = []
        for nama in NAMA:
            k = BENTUK[nama]
            a, alfa, slip = gerak(self.sudut, k, self.mu_s, self.mu_k)
            self.benda.append({"nama": nama, "k": k, "a": a, "alfa": alfa, "slip": slip,
                               "t_teori": waktu_teori(a), "t_ukur": None})
        self.t = 0.0

    def keadaan(self, i, t=None):
        b = self.benda[i]
        t = self.t if t is None else t
        tf = b["t_teori"]
        te = min(t, tf)
        s = 0.5 * b["a"] * te ** 2
        v = b["a"] * te
        phi = 0.5 * b["alfa"] * te ** 2
        return s, v, phi

    def maju(self, dt):
        self.t += dt
        for i, b in enumerate(self.benda):
            if b["t_ukur"] is None:
                s_baru = 0.5 * b["a"] * self.t ** 2
                if s_baru >= PANJANG:
                    s_lama = 0.5 * b["a"] * (self.t - dt) ** 2
                    frac = (PANJANG - s_lama) / (s_baru - s_lama)
                    b["t_ukur"] = (self.t - dt) + frac * dt
        return self.selesai()

    def selesai(self):
        return all(b["t_ukur"] is not None for b in self.benda)

    def baris_data(self):
        out = []
        for b in self.benda:
            out.append("%g %s %g %g %d %.5f %.5f %.5f\n" % (
                self.sudut, b["nama"].replace(" ", "_"), b["k"], self.mu_s,
                1 if b["slip"] else 0, b["t_ukur"], b["t_teori"], b["a"]))
        return out

KEPALA_DATA = "# sudut_derajat bentuk k mu_s slip t_ukur_s t_teori_s a_ms2\n"

def simpan_data(balapan, mode="a", jalur=None):
    folder = os.path.join(FOLDER, "data")
    os.makedirs(folder, exist_ok=True)
    jalur = jalur or os.path.join(folder, "percobaan.dat")
    baru = mode == "w" or not os.path.exists(jalur)
    with open(jalur, "w" if baru else "a", encoding="utf-8") as f:
        if baru:
            f.write(KEPALA_DATA)
        f.writelines(balapan.baris_data())
    with open(os.path.join(folder, "percobaan_param.gp"), "w", encoding="utf-8") as f:
        f.write("g = %g\nL = %g\n" % (G, PANJANG))
        for i, nama in enumerate(NAMA, 1):
            f.write("k%d = %g\n" % (i, BENTUK[nama]))
    return jalur

class Aplikasi:
    def __init__(self):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import Button, Slider
        from matplotlib.patches import Circle, Polygon

        self.plt, self.Circle, self.Polygon = plt, Circle, Polygon
        self.bal = Balapan()
        self.jalan = False
        self.kecepatan = 1.0
        self.pesan = "Tekan Mulai (atau spasi)."

        self.fig = plt.figure(figsize=(12.5, 7.2))
        self.fig.canvas.manager.set_window_title("Simulasi bidang miring") if hasattr(
            self.fig.canvas, "manager") and self.fig.canvas.manager else None
        self.ax_r = self.fig.add_axes([0.03, 0.47, 0.54, 0.50])
        self.ax_s = self.fig.add_axes([0.66, 0.74, 0.31, 0.21])
        self.ax_v = self.fig.add_axes([0.66, 0.42, 0.31, 0.21])
        self.ax_i = self.fig.add_axes([0.03, 0.17, 0.54, 0.24])
        self.ax_i.axis("off")

        ax_sd = self.fig.add_axes([0.10, 0.10, 0.30, 0.025])
        ax_mu = self.fig.add_axes([0.10, 0.06, 0.30, 0.025])
        ax_kc = self.fig.add_axes([0.10, 0.02, 0.30, 0.025])
        self.sl_sudut = Slider(ax_sd, "Sudut (°)", 1, 35, valinit=10, valstep=0.5)
        self.sl_mu = Slider(ax_mu, "μ_s", 0.05, 1.0, valinit=float(P["mu_s"]), valstep=0.01)
        self.sl_kec = Slider(ax_kc, "Kecepatan", 0.2, 2.0, valinit=1.0, valstep=0.1)
        self.sl_sudut.on_changed(lambda _: self.ulang())
        self.sl_mu.on_changed(lambda _: self.ulang())
        self.sl_kec.on_changed(lambda v: setattr(self, "kecepatan", v))

        self.btn_mulai = Button(self.fig.add_axes([0.50, 0.095, 0.08, 0.04]), "Mulai")
        self.btn_ulang = Button(self.fig.add_axes([0.50, 0.050, 0.08, 0.04]), "Ulang")
        self.btn_simpan = Button(self.fig.add_axes([0.50, 0.005, 0.08, 0.04]), "Simpan")
        self.btn_mulai.on_clicked(lambda _: self.balik())
        self.btn_ulang.on_clicked(lambda _: self.ulang())
        self.btn_simpan.on_clicked(lambda _: self.simpan())
        self.fig.canvas.mpl_connect("key_press_event", self.tombol)

        self.ulang()

    def tombol(self, e):
        if e.key == " ":
            self.balik()

    def balik(self):
        if self.bal.selesai():
            self.ulang()
        self.jalan = not self.jalan
        self.btn_mulai.label.set_text("Jeda" if self.jalan else "Mulai")
        self.pesan = "Berjalan..." if self.jalan else "Dijeda."
        self.gambar()

    def ulang(self):
        self.jalan = False
        self.btn_mulai.label.set_text("Mulai")
        self.bal.atur(self.sl_sudut.val, self.sl_mu.val)
        t_maks = max(b["t_teori"] for b in self.bal.benda) * 1.05
        self.tt = np.linspace(0, t_maks, 300)
        self.pesan = "Tekan Mulai (atau spasi)."
        self.siapkan_gambar()
        self.gambar()

    def simpan(self):
        if not self.bal.selesai():
            self.pesan = "Tunggu semua benda sampai garis finis dulu."
        else:
            jalur = simpan_data(self.bal)
            self.pesan = "Tersimpan: %s" % os.path.relpath(jalur, FOLDER)
        self.gambar()

    def maju(self, dt):
        if self.jalan:
            if self.bal.maju(dt):
                self.jalan = False
                self.btn_mulai.label.set_text("Mulai")
                self.pesan = "Selesai. Klik Simpan untuk menyimpan hasil."
        self.gambar()

    def siapkan_gambar(self):
        th = math.radians(self.bal.sudut)
        H, W = PANJANG * math.sin(th), PANJANG * math.cos(th)
        self.geser = W + 0.5
        ax = self.ax_r
        ax.clear()
        ax.set_aspect("equal")
        ax.set_xlim(-0.4, 3 * self.geser - 0.1)
        ax.set_ylim(-0.35, max(H, 0.8) + 0.45)
        ax.axis("off")
        self.garis_r = []
        for i, b in enumerate(self.bal.benda):
            x0 = i * self.geser
            ax.add_patch(self.Polygon([(x0, H), (x0 + W, 0), (x0, 0)], closed=True,
                                      fc="#f1f1f1", ec="#999999", lw=1))
            ax.plot([x0 + W, x0 + W], [0, 0.12], color="#333333", lw=2)
            warna = "#d63031" if b["slip"] else WARNA[i]
            ax.text(x0 + 0.02, H + 0.12, b["nama"] + (" (SLIP)" if b["slip"] else ""),
                    color=warna, fontsize=10, fontweight="bold")
        self.lingkaran, self.jari = [], []
        for i in range(3):
            c = self.Circle((0, 0), R_TAMPIL, fc=WARNA[i], ec="#222222", alpha=0.85, zorder=5)
            ax.add_patch(c)
            (j,) = ax.plot([], [], color="white", lw=2.2, zorder=6)
            self.lingkaran.append(c)
            self.jari.append(j)
        self.th, self.H, self.W = th, H, W

        for ax_g, judul, sat in ((self.ax_s, "Posisi s(t)", "m"), (self.ax_v, "Kecepatan v(t)", "m/s")):
            ax_g.clear()
            ax_g.set_title(judul, fontsize=10)
            if ax_g is self.ax_v:
                ax_g.set_xlabel("t (s)", fontsize=9)
            ax_g.set_ylabel(sat, fontsize=9)
            ax_g.grid(alpha=0.3)
            ax_g.set_xlim(0, self.tt[-1])
        self.ax_s.axhline(PANJANG, color="#999999", lw=1, ls="--")
        self.ax_s.set_ylim(0, PANJANG * 1.08)
        v_maks = max(b["a"] * b["t_teori"] for b in self.bal.benda)
        self.ax_v.set_ylim(0, v_maks * 1.1)
        self.gs, self.gv, self.ts, self.tv = [], [], [], []
        for i, b in enumerate(self.bal.benda):
            (l1,) = self.ax_s.plot([], [], color=WARNA[i], lw=2, label=b["nama"])
            (l2,) = self.ax_v.plot([], [], color=WARNA[i], lw=2)
            self.gs.append(l1)
            self.gv.append(l2)
        self.ax_s.legend(fontsize=8, loc="upper left")

    def gambar(self):
        b0 = self.bal
        for i in range(3):
            s, v, phi = b0.keadaan(i)
            x0 = i * self.geser
            px = x0 + s * math.cos(self.th)
            py = self.H - s * math.sin(self.th)
            nx, ny = math.sin(self.th), math.cos(self.th)
            cx, cy = px + R_TAMPIL * nx, py + R_TAMPIL * ny
            self.lingkaran[i].center = (cx, cy)
            sudut_putar = phi
            self.jari[i].set_data([cx, cx + R_TAMPIL * math.cos(-sudut_putar)],
                                  [cy, cy + R_TAMPIL * math.sin(-sudut_putar)])
            t_pakai = self.tt[self.tt <= b0.t]
            ss = [b0.keadaan(i, t)[0] for t in t_pakai]
            vv = [b0.keadaan(i, t)[1] for t in t_pakai]
            self.gs[i].set_data(t_pakai, ss)
            self.gv[i].set_data(t_pakai, vv)

        self.ax_i.clear()
        self.ax_i.axis("off")
        baris = ["Sudut %.1f°   μ_s %.2f   t = %.2f s" % (b0.sudut, b0.mu_s, b0.t),
                 "%-15s %5s %9s %9s %9s %9s" % ("Benda", "k", "a (m/s²)", "t teori", "t ukur", "keadaan")]
        for b in b0.benda:
            tu = "%.3f s" % b["t_ukur"] if b["t_ukur"] else "-"
            baris.append("%-15s %5.2f %9.3f %8.3fs %9s %9s" % (
                b["nama"], b["k"], b["a"], b["t_teori"], tu,
                "SLIP" if b["slip"] else "gelinding"))
        baris.append("")
        baris.append("Sudut kritis (μ_s=%.2f): " % b0.mu_s + ", ".join(
            "%s %.0f°" % (b["nama"].split()[0], sudut_kritis(b["k"], b0.mu_s)) for b in b0.benda))
        baris.append(self.pesan)
        self.ax_i.text(0, 1, "\n".join(baris), va="top", ha="left", family="monospace", fontsize=9)
        self.fig.canvas.draw_idle()

    def jalankan(self):
        from matplotlib.animation import FuncAnimation
        self.anim = FuncAnimation(self.fig, lambda _: self.maju(0.03 * self.kecepatan),
                                  interval=30, cache_frame_data=False)
        self.plt.show()

def uji(gambar=True):
    sudut_uji = [5, 10, 15, 25, 35]
    gagal = 0
    jalur = os.path.join(FOLDER, "data", "percobaan.dat")
    print("%6s %-15s %8s %8s %8s  %s" % ("sudut", "benda", "t_ukur", "t_teori", "selisih", "keadaan"))
    for n, sd in enumerate(sudut_uji):
        bal = Balapan(sd)
        while not bal.maju(0.001):
            pass
        for b in bal.benda:
            sel = abs(b["t_ukur"] - b["t_teori"])
            ok = sel < 0.002
            gagal += (not ok)
            print("%6.1f %-15s %8.4f %8.4f %8.5f  %s %s" % (
                sd, b["nama"], b["t_ukur"], b["t_teori"], sel,
                "SLIP" if b["slip"] else "gelinding", "" if ok else "<-- GAGAL"))
        simpan_data(bal, mode="w" if n == 0 else "a", jalur=jalur)

    bal = Balapan(10)
    while not bal.maju(0.001):
        pass
    t = [b["t_ukur"] for b in bal.benda]
    urut_ok = t[0] < t[1] < t[2]
    print("Urutan waktu bola < silinder < cincin pada 10°:", "LULUS" if urut_ok else "GAGAL")
    gagal += (not urut_ok)

    kr = sudut_kritis(1.0, 0.30)
    ok1 = not gerak(kr - 0.5, 1.0, 0.30, 0.25)[2] and gerak(kr + 0.5, 1.0, 0.30, 0.25)[2]
    print("Sudut kritis cincin %.1f° memisahkan gelinding dan slip:" % kr, "LULUS" if ok1 else "GAGAL")
    gagal += (not ok1)

    if gambar:
        import matplotlib
        matplotlib.use("Agg")
        app = Aplikasi()
        app.sl_sudut.set_val(10)
        app.jalan = True
        for _ in range(35):
            app.maju(0.03)
        app.fig.canvas.draw()
        print("Uji tampilan: selesai")
    print("Data uji:", os.path.relpath(jalur, FOLDER))
    print("HASIL: %s" % ("SEMUA LULUS" if gagal == 0 else "%d GAGAL" % gagal))
    return gagal

def main():
    ap = argparse.ArgumentParser(description="Simulasi benda menggelinding pada bidang miring")
    ap.add_argument("--uji", action="store_true", help="uji otomatis tanpa jendela")
    ap.add_argument("--tanpa-gambar", action="store_true", help="dengan --uji: lewati uji tampilan")
    args = ap.parse_args()
    if args.uji:
        if not args.tanpa_gambar:
            import matplotlib
            matplotlib.use("Agg")
        sys.exit(1 if uji(gambar=not args.tanpa_gambar) else 0)
    Aplikasi().jalankan()

if __name__ == "__main__":
    main()
