# Project-Fisika-Terapan
Project Fisika Terapan_Oktavian Fasya Dwi Kurniawan(2042261009)_Niratih Khoirun Niswah(2042261074)_1A 

Dosen Pembimbing: Ahmad Radhy, S.Si, M.Si 

Dinamika Rotasi: Simulasi Gerak Menggelinding pada Bidang Miring
Fisika Terapan

Isi
  Simulasi_Python.py                  simulasi utama (hasil di folder hasil/)
  Simulasi_Matlab.m                   uji validitas di MATLAB
  parameter.json                      parameter simulasi
  laporan_latex/main.tex              sumber paper (LaTeX, format IEEE)
  laporan_latex/main_mdpi.tex         sumber paper (LaTeX, format MDPI)
  laporan_latex/Simulasi_Python_Data.py          menyiapkan data, tabel, dan angka paper
  laporan_latex/Simulasi_Python_Interaktif.py    simulasi interaktif
  laporan_latex/gnuplot/Simulasi_Gnuplot.gp              grafik paper
  laporan_latex/gnuplot/Simulasi_Gnuplot_Percobaan.gp    grafik hasil percobaan

Urutan menjalankan
  python Simulasi_Python.py
  cd laporan_latex
  python Simulasi_Python_Data.py
  gnuplot gnuplot/Simulasi_Gnuplot.gp
  latexmk -pdf main.tex        (atau main_mdpi.tex untuk format MDPI)

Simulasi interaktif (dari folder laporan_latex)
  python Simulasi_Python_Interaktif.py
  python Simulasi_Python_Interaktif.py --uji
  gnuplot gnuplot/Simulasi_Gnuplot_Percobaan.gp

Uji validitas MATLAB (dari folder ini)
  Simulasi_Matlab

Kebutuhan: Python 3 (numpy, matplotlib), Gnuplot, LaTeX, MATLAB R2016b atau lebih baru.
