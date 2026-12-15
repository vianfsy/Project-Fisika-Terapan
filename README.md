# Project Fisika Terapan: Dinamika Rotasi

Simulasi Gerak Menggelinding pada Bidang Miring

- Penyusun: Oktavian Fasya Dwi Kurniawan (2042261009) dan Niratih Khoirun Niswah (2042261074)
- Kelas: 1A, Teknik Instrumentasi ITS
- Mata kuliah: Fisika Terapan
- Dosen pembimbing: Ahmad Radhy, S.Si, M.Si

## Ringkasan

Simulasi bola pejal, silinder pejal, dan cincin yang menggelinding tanpa slip pada bidang miring (5°, 10°, 15°, panjang lintasan 2 m). Program membandingkan hasil numerik dengan solusi analitik, menghitung sudut kritis slip, dan menganalisis kecukupan alat ukur (stopwatch dan photogate).

## Isi repository

| Berkas | Keterangan |
|---|---|
| `Simulasi_Python.py` | Simulasi utama, hasil ke folder `hasil/` |
| `Simulasi_Matlab.m` | Uji validitas di MATLAB |
| `parameter.json` | Parameter simulasi |
| `laporan_latex/main_twoline.tex` | Sumber paper format IEEE (dua kolom) |
| `laporan_latex/main_oneline.tex` | Sumber paper format MDPI (satu kolom) |
| `laporan_latex/Simulasi_Python_Data.py` | Menyiapkan data, tabel, dan angka paper |
| `laporan_latex/Simulasi_Python_Interaktif.py` | Simulasi interaktif |
| `laporan_latex/gnuplot/Simulasi_Gnuplot.gp` | Grafik untuk paper |
| `laporan_latex/gnuplot/Simulasi_Gnuplot_Percobaan.gp` | Grafik hasil simulasi interaktif |

## Kebutuhan

Python 3 (numpy, matplotlib), Gnuplot 5 atau lebih baru, LaTeX (pdflatex), dan MATLAB R2016b atau lebih baru untuk uji validitas.

## Cara menjalankan

Jalankan dari folder paling luar repository, secara berurutan:

```
python Simulasi_Python.py
cd laporan_latex
python Simulasi_Python_Data.py
gnuplot gnuplot/Simulasi_Gnuplot.gp
pdflatex main_twoline.tex
pdflatex main_twoline.tex
pdflatex main_oneline.tex
pdflatex main_oneline.tex
```

Hasilnya `main_twoline.pdf` (format IEEE) dan `main_oneline.pdf` (format MDPI). Setiap berkas dikompilasi dua kali supaya nomor gambar, tabel, dan referensi terisi.

## Uji validitas MATLAB

Dari folder paling luar, jalankan `Simulasi_Matlab` di MATLAB. Skrip memeriksa kesesuaian simulasi dengan rumus analitik, kekekalan energi, orde konvergensi, dan sudut kritis.

## Simulasi interaktif

Dari folder `laporan_latex`:

```
python Simulasi_Python_Interaktif.py
python Simulasi_Python_Interaktif.py --uji
gnuplot gnuplot/Simulasi_Gnuplot_Percobaan.gp
```
